"""Time speech articulation and composite it onto the fictional presenter."""
import json
import math
import subprocess
import sys

from common import CACHE, FPS, PUBLIC, SCENES, run, use_virtualenv

use_virtualenv()
import numpy as np
from PIL import Image, ImageFilter

AVATAR = PUBLIC / "avatar"
CACHE = CACHE / "avatar"
CACHE.mkdir(parents=True, exist_ok=True)
WIDTH, HEIGHT = 1120, 840
# Landmarks measured on the included ImageGen portrait in native coordinates.
FACE = (549, 170, 940, 629)
EYES = ((655, 341), (806, 327))
MOUTH = (747, 496)
LANDMARKS = (*EYES, (744, 425), (686, 497), (806, 477))
FFHQ = ((.377, .469), (.623, .469), (.501, .613), (.393, .725), (.612, .725))
ORIGINAL = Image.open(AVATAR / "presenter.png").convert("RGB")
AUDIO_RATE = 16000


def conditioning(signal):
    rate, fft, hop = 16000, 800, 200
    signal = np.concatenate((signal[:1], signal[1:] - .97 * signal[:-1]))
    padded = np.pad(signal, fft // 2, mode="reflect")
    windows = np.lib.stride_tricks.sliding_window_view(padded, fft)[::hop]
    hann = np.hanning(fft + 1)[:-1]
    spectra = np.abs(np.fft.rfft(windows * hann, axis=1))

    # Slaney mel filter bank with the original model's expected band limits.
    def hz_to_mel(hz):
        return np.where(hz < 1000, hz * .015, 15 + np.log(np.maximum(hz, 1) / 1000) / (np.log(6.4) / 27))

    mel = np.linspace(hz_to_mel(55), hz_to_mel(7600), 82)
    hz = np.where(mel < 15, mel / .015, 1000 * np.exp((mel - 15) * np.log(6.4) / 27))
    frequencies = np.linspace(0, rate/2, fft // 2 + 1)
    change = np.diff(hz)
    rising = (frequencies[None,:] - hz[:-2,None]) / change[:-1,None]
    falling = (hz[2:,None] - frequencies[None,:]) / change[1:,None]
    weights = np.maximum(0,np.minimum(rising, falling)) * (2 / (hz[2:] - hz[:-2]))[:,None]
    mel_power = weights @ spectra.T
    return (np.log10(np.maximum(1e-5, mel_power)) * 1.6 + 3.2).clip(-4, 4)


def source_to_aligned(size):
    """Fit a similarity transform to the five reference landmarks."""
    design, target = [], []
    for (x, y), (u, v) in zip(LANDMARKS, FFHQ):
        design.extend(((x, -y, 1, 0), (y, x, 0, 1)))
        target.extend((u*size, v*size))
    a, b, tx, ty = np.linalg.lstsq(design, target, rcond=None)[0]
    return np.array(((a, -b, tx), (b, a, ty), (0, 0, 1)))


def speech_signal(id):
    path = AVATAR.parent / "audio" / f"narration-{id}.wav"
    pcm = run("ffmpeg", "-v", "error", "-i", path, "-ar", AUDIO_RATE,
              "-ac", 1, "-f", "f32le", "-", capture=True)
    return np.frombuffer(pcm.stdout, dtype="<f4")


def ease(value):
    x = np.clip(value, 0, 1)
    return x*x*(3-2*x)


def speech_controls(signal, count, speech):
    """Carry articulation through consonants, then settle over actual pauses."""
    t = np.arange(count) / FPS
    power = np.concatenate(([0], np.cumsum(signal.astype(np.float64)**2)))
    centers = np.rint(t*AUDIO_RATE).astype(int)
    start = np.maximum(0, centers - 310)
    stop = np.minimum(len(signal), centers + 310)
    rms = np.sqrt((power[stop]-power[start])/np.maximum(1, stop-start))
    mouth = np.zeros(count)
    for line in speech:
        active = np.flatnonzero((t >= line["from"]-.025) & (t <= line["to"]+.025) & (rms > .0042))
        if active.size:
            groups = np.split(active, np.flatnonzero(np.diff(active) > 4)+1)
            for group in groups:
                rise = ease((t*FPS-group[0]+1.8)/2.8)
                settle = ease((group[-1]+3.2-t*FPS)/3.4)
                mouth = np.maximum(mouth, rise*settle)
    # Speech prominence changes expression across a phrase, rather than on each frame.
    weights = np.hanning(15)
    smoothed = np.convolve(np.minimum(rms, .22), weights/weights.sum(), mode="same")
    floor, ceiling = np.quantile(smoothed[smoothed > .009], [.30, .86]) if np.any(smoothed > .009) else (0, 1)
    emphasis = ease((smoothed-floor)/max(.018, ceiling-floor))
    return t, mouth, emphasis


def prepare(scene, id, model, speech):
    if model == "edtalk":
        matrix = source_to_aligned(256)
        face = ORIGINAL.transform((256, 256), Image.Transform.AFFINE,
                                  np.linalg.inv(matrix)[:2].ravel(), Image.Resampling.BICUBIC)
        target = np.asarray(face, dtype=np.float32).transpose(2, 0, 1) / 255
    else:
        face = ORIGINAL.crop(FACE).resize((96, 96), Image.Resampling.LANCZOS)
        original = np.asarray(face, dtype=np.float32)[:, :, ::-1] / 255
        masked = original.copy()
        masked[48:] = 0
        target = np.concatenate((masked, original), axis=2).transpose(2, 0, 1)
    target.astype("<f4").tofile(CACHE/"face.f32")

    signal = speech_signal(id)
    count = (scene["to"]-scene["from"])*FPS
    bank = conditioning(np.pad(signal, (0, 4800)))
    # EDTalk was trained with two frames of leading context at 25 fps.
    offset = -6 if model == "edtalk" else -2
    start = (np.arange(count)*80/FPS).astype(int)+offset
    bins = np.clip(start[:, None]+np.arange(16), 0, bank.shape[1]-1)
    bank[:, bins].transpose(1, 0, 2).astype("<f4").tofile(CACHE/f"mel-{id}.f32")
    _, mouth, _ = speech_controls(signal, count, speech)
    infer = np.convolve(mouth > .005, np.ones(3), mode="same") > 0
    infer.astype(np.uint8).tofile(CACHE/f"active-{id}.bin")


def eye_warp(frame, center, close, lift):
    """Move each eyelid toward a common closure line, keeping the lashes intact."""
    eye_x, eye_y = center
    bounds = (eye_x-47, eye_y-78, eye_x+47, eye_y+30)
    pixels = np.asarray(frame.crop(bounds), dtype=np.float32)
    y, x = np.indices(pixels.shape[:2], dtype=np.float32)
    x -= 47
    y -= 78
    width = np.sqrt(np.maximum(0, 1-(x/44)**2))
    tilt = (-.095 if eye_x < 730 else -.065)*x
    upper = tilt - 11*width - .6
    lower = tilt + 8*width + .6
    lid = close*width**1.35
    seam = tilt + 4*width
    shut_upper = upper + (seam-upper)*lid
    shut_lower = lower + (seam-lower)*lid*.94
    between = upper + (y-shut_upper)/np.maximum(.6, shut_lower-shut_upper)*(lower-upper)
    above = y + (upper-shut_upper)*ease((y+35)/np.maximum(1, shut_upper+35))
    below = y + (lower-shut_lower)*ease((25-y)/np.maximum(1, 25-shut_lower))
    source_y = np.where(y < shut_upper, above, np.where(y > shut_lower, below, between))
    brow = np.exp(-((x+4)/32)**4-((y+42)/19)**2)
    source_y = np.clip(source_y + lift*brow+78, 0, pixels.shape[0]-1)
    top = source_y.astype(np.int32)
    bottom = np.minimum(top+1, pixels.shape[0]-1)
    fraction = (source_y-top)[..., None]
    columns = np.indices(top.shape)[1]
    warped = pixels[top, columns]*(1-fraction) + pixels[bottom, columns]*fraction
    frame.paste(Image.fromarray(np.rint(warped).astype(np.uint8)), bounds)


def expression_tracks(t, emphasis, speech, id):
    """Build restrained, shot-specific presentation beats from the spoken lines."""
    blink_marks = [(line["to"]+following["from"])*.5-.018 for line, following in zip(speech, speech[1:])]
    blink_marks.extend(line["from"]+(line["to"]-line["from"])*.47
                       for line in speech if line["to"]-line["from"] > 4)
    blink_marks.append(speech[-1]["to"]+.32)
    blink = np.zeros_like(t)
    for i, mark in enumerate(sorted(blink_marks)):
        # Faster close than recovery. The lids stay together for about one frame.
        down = ease((t-mark+.078)/(.071+.006*(i % 2)))
        up = ease((mark+.112-t)/.099)
        blink = np.maximum(blink, down*up)
    first, *later = speech
    lift = 3.7*np.exp(-((t-first["from"]-.25)/.31)**2)+2.0*emphasis
    settling = ease((t-speech[-1]["to"]+.24)/.48)
    for line in later:
        lift += 2.2*np.exp(-((t-line["from"]-.34)/.37)**2)
    lift *= 1-.8*settling
    nod_peak = first["from"]+(first["to"]-first["from"])*.64
    nod = 4.8*np.exp(-((t-nod_peak)/.44)**2)
    for line in later:
        peak = line["from"]+(line["to"]-line["from"])*.68
        nod += 3.8*np.exp(-((t-peak)/.53)**2)
    phase = .45 if id == "02" else 1.8
    roll = .0038*np.sin(1.34*t+phase)+.0022*np.sin(.66*t+1.4)
    pan = 2.2*np.sin(.91*t+phase)
    breath = 1.6*np.sin(1.69*t+.38)
    return blink, lift, nod+breath, roll, pan


def frame_camera(frame, pan, nod, roll):
    # Keep a little overscan for the small changes in gaze level and posture.
    scale = frame.width/WIDTH/1.026
    c, s = math.cos(roll)*scale, math.sin(roll)*scale
    x = frame.width*.5+pan
    y = frame.height*.5+nod
    affine = (c, -s, x-c*WIDTH*.5+s*HEIGHT*.5, s, c, y-s*WIDTH*.5-c*HEIGHT*.5)
    return frame.transform((WIDTH, HEIGHT), Image.Transform.AFFINE, affine, Image.Resampling.BICUBIC)


def compose(scene, id, model, speech):
    size = 256 if model == "edtalk" else 96
    patches = np.fromfile(CACHE/f"lips-{id}.rgb", dtype=np.uint8).reshape(-1, size, size, 3)
    if len(patches) != (scene["to"]-scene["from"])*FPS:
        raise ValueError(f"Presenter {id} received {len(patches)} frames for a different scene duration.")
    t, mouth, prominence = speech_controls(speech_signal(id), len(patches), speech)
    blink, lift, nod, roll, pan = expression_tracks(t, prominence, speech, id)
    roi = (597, 427, 899, 611)
    width, height = roi[2]-roi[0], roi[3]-roi[1]
    local_to_photo = np.array(((1, 0, roi[0]), (0, 1, roi[1]), (0, 0, 1)))
    if model == "edtalk":
        roi_to_model = source_to_aligned(size) @ local_to_photo
    else:
        sx, sy = size/(FACE[2]-FACE[0]), size/(FACE[3]-FACE[1])
        roi_to_model = np.array(((sx, 0, -sx*FACE[0]), (0, sy, -sy*FACE[1]), (0, 0, 1))) @ local_to_photo
    y, x = np.indices((height, width), dtype=np.float32)
    x += roi[0]-MOUTH[0]
    y += roi[1]-MOUTH[1]
    radius = (x/127)**2+((y-7)/72)**2
    mask = ease((1-radius)/.76)
    lip_area = np.exp(-(x/73)**6-((y-7)/39)**6)
    neutral = ORIGINAL.crop(roi)
    neutral_pixels = np.asarray(neutral, dtype=np.float32)
    texture = neutral_pixels - np.asarray(neutral.filter(ImageFilter.GaussianBlur(2.2)), dtype=np.float32)
    skin_ring = (radius > .68) & (radius < .90) & (lip_area < .07)
    color_offset = None
    dest = AVATAR/f"presenter-{id}.mp4"
    temp = CACHE/f"presenter-{id}.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-video_size", f"{WIDTH}x{HEIGHT}", "-framerate", str(FPS), "-i", "-", "-an",
           "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-g", "15",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temp)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        assert encoder.stdin is not None
        for i, raw_patch in enumerate(patches):
            frame = ORIGINAL.copy()
            if mouth[i] > .005:
                current = raw_patch.astype(np.float32)
                previous = patches[max(0, i-1)].astype(np.float32)
                following = patches[min(i+1, len(patches)-1)].astype(np.float32)
                # Dampen low-level frame jitter while keeping fast consonant closures.
                change = np.maximum(np.abs(previous-current).mean(axis=2), np.abs(following-current).mean(axis=2))
                trace = .20*np.exp(-change/17)
                filtered = current + trace[..., None]*(previous+following-2*current)
                image = Image.fromarray(np.rint(filtered).astype(np.uint8))
                local = image.transform((width, height), Image.Transform.AFFINE,
                                        roi_to_model[:2].ravel(), Image.Resampling.BICUBIC)
                rgb = np.asarray(local, dtype=np.float32)
                delta = np.clip(np.median((neutral_pixels-rgb)[skin_ring], axis=0), -28, 28)
                color_offset = delta if color_offset is None else .76*color_offset+.24*delta
                restored = np.uint8(np.clip(rgb+color_offset+texture*(.53*(1-lip_area[..., None])), 0, 255))
                alpha = Image.fromarray(np.uint8(mask*mouth[i]*255))
                frame.paste(Image.fromarray(restored), roi, alpha)
            for eye, amount in zip(EYES, (1, .88)):
                eye_warp(frame, eye, blink[i], lift[i]*amount)
            moving = frame_camera(frame, pan[i], nod[i], roll[i])
            encoder.stdin.write(moving.tobytes())
        encoder.stdin.close()
        if encoder.wait() != 0:
            raise SystemExit("FFmpeg failed while encoding the avatar.")
    temp.replace(dest)
    print(f"{dest.name}: {len(patches)} frames with {model} articulation and facial expression.")


if __name__ == "__main__":
    stage, id, model = sys.argv[1:]
    scene = next(scene for scene in SCENES if scene["id"] == id)
    speech = json.loads((CACHE.parent/"speech.json").read_text())["scenes"][id]
    {"prepare": prepare, "compose": compose}[stage](scene, id, model, speech)
