"""Build SRT and Remotion cues from the measured timing of the scene recordings."""
import json
import textwrap
from common import CACHE, OUTPUT, PUBLIC, ROOT, SCENES

measured = json.loads((CACHE / "speech.json").read_text())["scenes"]
cues = []


def stamp(seconds):
    milliseconds = round(seconds * 1000)
    seconds, remainder = divmod(milliseconds, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{remainder:03}"


def caption_text(text):
    # The line breaks and display orthography do not change the recording.
    return text.replace("twenty-nine percent","29%").replace("forty-four percent","44%")


for scene in SCENES:
    for item in measured[scene["id"]]:
        text = caption_text(item["text"])
        parts = textwrap.wrap(text, width=63, break_long_words=False, break_on_hyphens=False)
        if len(parts) > 2:
            raise ValueError(f"Caption exceeds two lines: {text}")
        cues.append({"from":round(scene["from"]+item["from"],4), "to":round(scene["from"]+item["to"],4),
                     "text":"\n".join(parts)})

assert all(a["to"] <= b["from"] for a,b in zip(cues,cues[1:])), "Overlapping subtitle cues"
srt = "\n\n".join(f"{i}\n{stamp(c['from'])} --> {stamp(c['to'])}\n{c['text']}" for i,c in enumerate(cues,1)) + "\n"
for path in (OUTPUT/"captions.srt", PUBLIC/"subtitles/captions.srt"):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(srt)
(ROOT/"src/config/sync.json").write_text(json.dumps({"cues":cues,"lines":measured},ensure_ascii=False,indent=2)+"\n")
script = ["# Narration", "", "The edit and speech tracks use the following recording script. Subtitles use standard typographic numerals for spoken percentages.", ""]
for scene in SCENES:
    start, stop = (f"{value//60:02d}:{value%60:02d}" for value in (scene["from"],scene["to"]))
    script.extend([f"## {start}–{stop} · {scene['name']}", "", *[item["text"] for item in measured[scene["id"]]], ""])
(ROOT/"research/narration.md").write_text("\n".join(script))
print(f"Published {len(cues)} measured English captions.")
