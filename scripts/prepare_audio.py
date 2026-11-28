"""Synthesize original sound design, duck it under narration, and master the mix."""
import json
import re
from common import CACHE, DURATION, PUBLIC, ROOT, SAMPLE_RATE, SCENES, run, use_virtualenv

use_virtualenv()
import numpy as np

AUDIO = PUBLIC / "audio"
SAMPLES = DURATION * SAMPLE_RATE
TAU = 2 * np.pi
rng = np.random.default_rng(6419)
speech = json.loads((CACHE/"speech.json").read_text())["scenes"]


def write_wave(file, signal, channels):
    run("ffmpeg","-y","-v","error","-f","f32le","-ar",SAMPLE_RATE,"-ac",channels,"-i","-",
        "-c:a","pcm_s24le",file,input=np.asarray(signal,dtype="<f4").tobytes())


def score():
    mix = np.zeros((SAMPLES,2),dtype=np.float32)
    progression = [
        (0,(43,50,58,62)), (8,(46,53,57,60)), (20,(45,52,55,60)), (29,(43,50,58,62)),
        (38,(39,46,53,55)), (50,(43,50,57,60)), (61,(46,53,58,62)), (73,(45,52,59,64)),
        (85,(46,53,57,60)), (96,(41,48,55,58)), (110,(43,50,57,62)), (115,(43,50,55,62)),
    ]
    for idx,(start,notes) in enumerate(progression):
        stop = min(DURATION, (progression[idx+1][0]+2.0 if idx+1<len(progression) else DURATION))
        t = np.arange(round((stop-start)*SAMPLE_RATE),dtype=np.float32)/SAMPLE_RATE
        envelope = np.sin(np.pi/2*np.minimum(1,t/2.3))**2 * np.sin(np.pi/2*np.minimum(1,(t[-1]-t)/2.3))**2
        layer = np.zeros((len(t),2),dtype=np.float32)
        for i,midi in enumerate(notes):
            hz = 440*2**((midi-69)/12)
            phase = rng.uniform(0,TAU)
            for side in range(2):
                osc = np.sin(TAU*hz*t*(1+(.00039 if side else -.00034))+phase+0.08*np.sin(TAU*.21*t+i))
                harmonics = np.sin(TAU*hz*2.00*t+phase) * .13 + np.sin(TAU*hz*3.0*t+phase) * .039
                motion = .76+.21*np.sin(.75*t+phase+side*.35)
                layer[:,side] += (osc + harmonics) * motion * (.025 if i==0 else .016)
        a = round(start*SAMPLE_RATE)
        mix[a:a+len(t)] += layer * envelope[:,None]

    trials = [73+speech["06"][i]["from"]+1.1 for i in (1,2)]
    marks = [(0.10,98,.042,2.0),(20.04,146,.024,1.5),(50.02,131,.028,1.7),
             (73.03,147,.035,1.7),(96.02,123,.026,1.4),(115.4,196,.051,3.8)]
    marks += [(time,340+70*i,.026,.60) for i,time in enumerate(trials)]
    for start,hz,level,tail in marks:
        t = np.arange(round(tail*SAMPLE_RATE),dtype=np.float32)/SAMPLE_RATE
        envelope = (1-np.exp(-33*t))*np.exp(-4*t/tail)*np.minimum(1,(t[-1]-t)/.07)
        tone = (np.sin(TAU*hz*t)+.22*np.sin(TAU*hz*1.51*t)+.08*np.sin(TAU*hz*2.13*t)) * envelope * level
        a = round(start*SAMPLE_RATE)
        mix[a:a+len(t),0] += tone*.85
        mix[a:a+len(t),1] += tone
    return mix


def voiceover():
    arrays = []
    for scene in SCENES:
        path = AUDIO/f"narration-{scene['id']}.wav"
        raw = run("ffmpeg","-v","error","-i",path,"-ar",SAMPLE_RATE,"-ac",1,"-f","f32le","-",capture=True)
        arrays.append(np.frombuffer(raw.stdout,dtype="<f4"))
    voice = np.concatenate(arrays)
    if len(voice) != SAMPLES:
        raise ValueError(f"Incorrect voice-over duration: {len(voice)} samples")
    return voice


CACHE.mkdir(exist_ok=True)
bed, voice, mix = (CACHE/f"{name}.wav" for name in ("score","voice","mix"))
write_wave(bed,score(),2)
write_wave(voice,voiceover(),1)
filtergraph = (
    "[0:a]aformat=channel_layouts=stereo[bed];"
    "[1:a]highpass=f=68,acompressor=threshold=0.12:ratio=2:attack=10:release=95,"
    "pan=stereo|c0=c0|c1=c0,asplit=2[key][voice];"
    "[bed][key]sidechaincompress=threshold=0.021:ratio=5:attack=55:release=420:"
    "makeup=1:knee=4:link=average[ducked];"
    "[voice][ducked]amix=inputs=2:weights='1 0.73':normalize=0[out]"
)
run("ffmpeg","-y","-v","error","-i",bed,"-i",voice,"-filter_complex",filtergraph,
    "-map","[out]","-c:a","pcm_s24le",mix)
target = "loudnorm=I=-16:TP=-1.55:LRA=12"
analysis = run("ffmpeg","-hide_banner","-i",mix,"-af",target+":print_format=json","-f","null","-",capture=True)
report = json.loads(re.findall(r"\{[^{}]*\}",analysis.stderr.decode())[-1])
params = {"I":"input_i","TP":"input_tp","LRA":"input_lra","thresh":"input_thresh"}
calibration = ":".join(f"measured_{key}={report[value]}" for key,value in params.items())
run("ffmpeg","-y","-v","error","-i",mix,"-af",
    target+":"+calibration+f":offset={report['target_offset']}:linear=true,"
    "alimiter=limit=0.836:attack=5:release=65:level=false:latency=true",
    "-ar",SAMPLE_RATE,"-t",DURATION,"-c:a","pcm_s24le",AUDIO/"master.wav")
manifest = ROOT/"src/config/media.json"
media = json.loads(manifest.read_text())
manifest.write_text(json.dumps({**media,"audio":True},indent=2)+"\n")
print("Mixed and mastered 120 seconds of stereo audio at 48 kHz.")
