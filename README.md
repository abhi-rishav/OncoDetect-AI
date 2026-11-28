# OncoDetect AI

**AI in Early Cancer Detection**  
Detect Earlier. Treat Smarter. Improve Lives.

A two-minute biotechnology capstone documentary about supervised deep learning in mammography, the Swedish MASAI randomized trial, and the role of radiologists. The Full HD cut contains eight narrated scenes, illustrated microscopy, simulated medical images, original sound design and burned-in English subtitles.

## Submission files

| File | Purpose |
| --- | --- |
| [output/OncoDetect_AI_1080p.mp4](output/OncoDetect_AI_1080p.mp4) | 1920 × 1080, 30 fps, H.264 with stereo AAC at 48 kHz. Upload this file for playback. |
| [output/captions.srt](output/captions.srt) | Standalone English captions, matching the captions in the film. |
| [output/thumbnail.png](output/thumbnail.png) | Full HD title artwork. |
| [output/quality_report.md](output/quality_report.md) | Format, loudness, decoding and review results. |
| [research/references.md](research/references.md) | Scientific bibliography and DOI or PubMed links. |
| [research/storyboard.md](research/storyboard.md) | Eight-scene storyboard with edit and frame boundaries. |
| [research/narration.md](research/narration.md) | Recording script. The WAV files are in public/audio. |
| [research/ai_tool_usage.md](research/ai_tool_usage.md) | AI production history, model hashes and production environment. |

The medical images and diagrams are educational simulations. The numbers in the trial chart are published study results. The [claim-by-claim source notes](research/claims_and_sources.md) cover scope, the 2026 follow-up and how the rounded rates relate to the reported 29% relative increase. See the [asset credits](research/asset_licenses.md) for license terms.

## Setup

Use Node.js 20 or newer, Python 3.11–3.14, FFmpeg and FFprobe, curl, and Google Chrome or Chromium. Production was verified on an Apple silicon Mac. On macOS with Homebrew, an available FFmpeg installation can be installed with `brew install ffmpeg`. Rendering on Linux requires Chromium’s normal system libraries. Remotion can download its Chromium build if you leave the browser path unset and have network access.

```bash
npm install
npm run setup
npm run build:video
```

Setup creates a local Python virtual environment and downloads the public Kokoro ONNX model to .cache. Once dependencies, model weights and Chrome are available, narration synthesis, rendering and export run locally. No service account or paid API is required.

## Commands

| Command | Result |
| --- | --- |
| `npm run setup` | Check tools, set up Python and download the model artifacts. |
| `npm run models` | Download the narration model. |
| `npm run assets` | Regenerate the seeded cell and mammogram illustrations. |
| `npm run narration` | Generate eight 48 kHz scene WAVs and measure the scene-local speech boundaries. |
| `npm run audio` | Create the score and accents, duck them beneath speech and master the mix. |
| `npm run captions` | Update the SRT, Remotion cue data and narration document. |
| `npm run preview` | Open Remotion Studio. Select the OncoDetectAI composition and scrub the timeline. |
| `npm run review` | Render the title thumbnail and 17 QA stills into output. |
| `npm run typecheck` | Check TypeScript types. |
| `npm run render:1080p` | Render and export the Full HD MP4 from prepared assets. Append `-- --with-review` to refresh stills during the render. |
| `npm run render:4k` | Optional 3840 × 2160 export of the same composition. The raster source detail remains limited to the original assets. |
| `npm run validate` | Decode and verify the Full HD export and write the QA report. Pass a custom file with `npm run validate -- output/OncoDetect_AI_4K.mp4`. |
| `npm run build:video` | Generate the production assets, type-check, render Full HD and validate the export. |

To change a scene, edit its React component in src/scenes. Shared diagrams live in src/components and typography and framing are in src/film.css. The shot boundaries, lead-ins and narration are in src/config/production.json. After editing dialogue or scene timing, rerun the full build so the voice, cue data and soundtrack agree. Update the [verified source notes](research/claims_and_sources.md) whenever a substantive scientific claim changes.

## Environment

Copy .env.example to .env and load it with `set -a; source .env; set +a`. CHROME_EXECUTABLE is useful when Chrome is installed at a custom path. RENDER_CONCURRENCY controls the number of rendering tabs. TTS_VOICE selects a Kokoro voice and TTS_SPEED overrides the editorial scene defaults. The generator rejects adjustments that would require more than a modest fit correction. KOKORO_CACHE is the root of the local Transformers.js model tree.

## Troubleshooting and academic evidence

- If Remotion cannot launch Chrome, set CHROME_EXECUTABLE to the local binary. On macOS the standard installation is detected automatically. In a restricted coding environment, headless Chrome may require permission to launch and bind a local port.
- If rendering slows or runs out of memory, try RENDER_CONCURRENCY=3. Review renders are a quick way to verify an edit before regenerating the full video.
- If a download was interrupted, rerun the model download command with network access. Model hashes are listed in the [AI production record](research/ai_tool_usage.md).
- Capture genuine development evidence by opening Remotion Studio, moving the playhead to the appropriate scene and using the operating system’s screenshot command. For pixel-clean stills from the actual composition use `npm run review`. For technical evidence retain the validation report, npm build output and the AI production record.
- Regenerated video and WAV stems remain in the delivered workspace for submission or review. Git excludes them because of their size.

Technical references include the [Remotion rendering API](https://www.remotion.dev/docs/renderer/render-media) and [Kokoro ONNX model card](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX).
