"""Validate the exported video, captions and audio and write the QA report."""
import argparse
import json
import re
from fractions import Fraction
from pathlib import Path
from common import DURATION, FPS, OUTPUT, PRODUCTION, PUBLIC, ROOT, SCENES, run

parser = argparse.ArgumentParser()
parser.add_argument("video", type=Path, nargs="?")
args = parser.parse_args()
file = args.video or OUTPUT / "OncoDetect_AI_1080p.mp4"


def probe(path, count=False):
    options = ["-count_frames"] if count else []
    return json.loads(run("ffprobe", "-v", "error", *options, "-show_streams",
                          "-show_format", "-of", "json", path, capture=True).stdout)


print("Decoding and analyzing all video and audio frames.", flush=True)
metadata = probe(file, count=True)
video = next(s for s in metadata["streams"] if s["codec_type"] == "video")
audio = next(s for s in metadata["streams"] if s["codec_type"] == "audio")
inspection = run("ffmpeg", "-hide_banner", "-nostats", "-xerror", "-i", file,
                 "-vf", "blackdetect=d=0.033:pix_th=0.025:pic_th=0.99",
                 "-af", "loudnorm=I=-16:TP=-1:LRA=12:print_format=json", "-f", "null", "-", capture=True)
log = inspection.stderr.decode()
levels = json.loads(re.findall(r"\{[^{}]*\}", log)[-1])
sync = json.loads((ROOT / "src/config/sync.json").read_text())
captions = (OUTPUT / "captions.srt").read_text().strip().split("\n\n")
dimensions = (video["width"], video["height"])
width, height = PRODUCTION["width"], PRODUCTION["height"]
frame_count = int(video["nb_read_frames"])
fps = Fraction(video["avg_frame_rate"])
seconds = float(metadata["format"]["duration"])
lufs = float(levels["input_i"])
peak = float(levels["input_tp"])


def ms(stamp):
    h, m, s, millis = map(int, re.split(r"[:,]", stamp))
    return ((h * 60 + m) * 60 + s) * 1000 + millis


def caption_match():
    if len(captions) != len(sync["cues"]):
        return False
    for i, (cue, block) in enumerate(zip(sync["cues"], captions), 1):
        index, times, text = block.split("\n", 2)
        start, end = map(ms, times.split(" --> "))
        if (int(index), start, end, text) != (i, round(cue["from"] * 1000), round(cue["to"] * 1000), cue["text"]):
            return False
    return True


def scene_audio_correct():
    for scene in SCENES:
        path = PUBLIC / "audio" / f"narration-{scene['id']}.wav"
        stream = probe(path)["streams"][0]
        if int(stream["duration_ts"]) != (scene["to"] - scene["from"]) * 48000 or stream["sample_rate"] != "48000":
            return False
    return True


thumbnail_size = "—"
if (OUTPUT / "thumbnail.png").is_file():
    thumbnail = probe(OUTPUT / "thumbnail.png")["streams"][0]
    thumbnail_size = f"{thumbnail['width']} × {thumbnail['height']}"
results = [
    ("Exact container and track durations", f"{seconds:.3f} s", seconds == DURATION and
     all(abs(float(track["duration"]) - DURATION) < 0.001 for track in (video, audio))),
    ("Decoded video frames", str(frame_count), frame_count == DURATION * FPS),
    ("Frame rate", f"{fps} fps", fps == FPS),
    ("Frame size", f"{dimensions[0]} × {dimensions[1]}", dimensions in [(width,height),(width*2,height*2)]),
    ("Video codec and pixel format", f"{video['codec_name']} / {video['pix_fmt']}",
     video["codec_name"] == "h264" and video["pix_fmt"] == "yuv420p"),
    ("Audio codec, rate and channels", f"{audio['codec_name']} / {audio['sample_rate']} Hz / {audio['channels']} channels",
     audio["codec_name"] == "aac" and audio["sample_rate"] == "48000" and audio["channels"] == 2),
    ("Integrated loudness", f"{lufs:.2f} LUFS", abs(lufs+16) <= 1),
    ("Decoded AAC true peak", f"{peak:.2f} dBTP", peak <= -1.0),
    ("Unexpected near-black frames", "None detected" if "black_start:" not in log else "Detected", "black_start:" not in log),
    ("English SRT matches burned-in cue data", f"{len(captions)} cues", caption_match() and
     all(0 <= c["from"] < c["to"] <= DURATION for c in sync["cues"]) and
     all(a["to"] <= b["from"] for a,b in zip(sync["cues"],sync["cues"][1:]))),
    ("Scene narration tracks", "8 scene-aligned 48 kHz WAV files", scene_audio_correct()),
    ("PNG thumbnail", thumbnail_size, thumbnail_size == f"{width} × {height}"),
]
lines = ["# OncoDetect AI quality report", "", f"Validated export {file.name}.", "",
         "| Check | Observed | Result |", "| --- | --- | --- |"]
for name, measurement, passed in results:
    lines.append(f"| {name} | {measurement} | {'Pass' if passed else 'Fail'} |")
lines.extend(["", "FFmpeg decoded the entire export with errors treated as fatal. The near-black test allows the designed navy opening and fade. Loudness and true peak were calculated on the encoded AAC track.", ""])
manual = ROOT / "research/review_notes.md"
if manual.is_file():
    lines.extend([manual.read_text().strip(), ""])
summary = "\n".join(lines) + "\n"
(OUTPUT / "quality_report.md").write_text(summary)
print(summary)
if not all(passed for _, _, passed in results):
    raise SystemExit(1)
