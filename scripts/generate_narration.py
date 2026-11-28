"""Synthesize separate scene tracks and measure speech boundaries from PCM."""
import json
import os
from common import CACHE, PUBLIC, ROOT, SAMPLE_RATE, SCENES, run, use_virtualenv

use_virtualenv()
import numpy as np

audio_dir = PUBLIC / "audio"
audio_dir.mkdir(parents=True, exist_ok=True)
preset = os.getenv("TTS_VOICE", "af_heart")
run("node", ROOT / "scripts/narrate.mjs")


def decode(path):
    result = run("ffmpeg", "-v", "error", "-i", path, "-ac", 1, "-ar",
                 SAMPLE_RATE, "-f", "f32le", "-", capture=True)
    return np.frombuffer(result.stdout, dtype="<f4").copy()


def trim(clip):
    step = SAMPLE_RATE // 100
    used = clip[:len(clip) // step * step].reshape(-1, step)
    active = np.flatnonzero(np.sqrt(np.mean(used ** 2, axis=1)) > .006)
    if not len(active):
        raise ValueError("Speech clip contains no active audio")
    start = max(0, (active[0] - 3) * step)
    end = min(len(clip), (active[-1] + 7) * step)
    clip = clip[start:end].copy()
    fade = np.linspace(0, 1, 240)
    clip[:240] *= fade
    clip[-240:] *= fade[::-1]
    return clip


metadata = {"engine": "Kokoro-82M v1.0 ONNX q8", "voice": preset, "scenes": {}}
for scene in SCENES:
    tracks = [
        trim(decode(CACHE / "lines" / f"{scene['id']}-{index}.wav"))
        for index in range(len(scene["lines"]))
    ]
    speech_size = sum(len(track) for track in tracks)
    size = round((scene["to"] - scene["from"]) * SAMPLE_RATE)
    lead = round(scene["lead"] * SAMPLE_RATE)
    gap = round(.18 * SAMPLE_RATE)
    tail = round((3.09 if scene["id"] == "08" else .21) * SAMPLE_RATE)
    available = size - lead - tail - gap * (len(tracks) - 1)
    ratio = speech_size / available
    if ratio > 1.10:
        raise ValueError(f"Scene {scene['id']} needs {ratio:.2f}x speed. Shorten its lines.")
    if ratio > 1:
        # Modest, pitch-preserving time adjustment only when a take just exceeds its cut.
        tracks = [
            np.frombuffer(run(
                "ffmpeg", "-v", "error", "-f", "f32le", "-ar", SAMPLE_RATE, "-ac", "1",
                "-i", "-", "-af", f"atempo={ratio * 1.012:.5f}", "-f", "f32le", "-",
                input=track.astype("<f4").tobytes(), capture=True,
            ).stdout, dtype="<f4")
            for track in tracks
        ]
    track_mix = np.zeros(size, dtype="<f4")
    mark = lead
    lines = []
    for text, track in zip(scene["lines"], tracks):
        end = mark + len(track)
        if end > len(track_mix) - tail:
            raise ValueError(f"Scene {scene['id']} exceeds its narration window.")
        track_mix[mark:end] = track
        lines.append({"text": text, "from": round(mark / SAMPLE_RATE, 4), "to": round(end / SAMPLE_RATE, 4)})
        mark = end + gap
    run("ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", SAMPLE_RATE, "-ac", 1, "-i", "-",
        "-c:a", "pcm_s24le", audio_dir / f"narration-{scene['id']}.wav", input=track_mix.tobytes())
    metadata["scenes"][scene["id"]] = lines
    words = sum(len(line["text"].split()) for line in lines)
    print(f"Scene {scene['id']}: last speech at {lines[-1]['to']:.2f}s, articulated {60*words*SAMPLE_RATE/sum(map(len,tracks)):.0f} words/min.")
(CACHE / "speech.json").write_text(json.dumps(metadata, indent=2) + "\n")
