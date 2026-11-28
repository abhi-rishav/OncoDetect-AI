# OncoDetect AI quality report

Validated export OncoDetect_AI_1080p.mp4.

| Check | Observed | Result |
| --- | --- | --- |
| Exact container and track durations | 120.000 s | Pass |
| Decoded video frames | 3600 | Pass |
| Frame rate | 30 fps | Pass |
| Frame size | 1920 × 1080 | Pass |
| Video codec and pixel format | h264 / yuv420p | Pass |
| Audio codec, rate and channels | aac / 48000 Hz / 2 channels | Pass |
| Integrated loudness | -16.05 LUFS | Pass |
| Decoded AAC true peak | -1.55 dBTP | Pass |
| Unexpected near-black frames | None detected | Pass |
| English SRT matches burned-in cue data | 24 cues | Pass |
| Scene narration tracks | 8 scene-aligned 48 kHz WAV files | Pass |
| PNG thumbnail | 1920 × 1080 | Pass |

FFmpeg decoded the entire export with errors treated as fatal. The near-black test allows the designed navy opening and fade. Loudness and true peak were calculated on the encoded AAC track.

## Visual and synchronization review

- Checked six frames decoded from the revised introduction and closing after replacing the on-screen presenter with illustrative microscopy and a simulated mammogram. The subtitles, screening titles and reference-card dissolve retain their original timing.
- Reviewed the title and subtitle placement, simulation disclosures, the trial chart’s 5.0 and 6.4 values, both percentage labels, and the screening workload and mortality wording.
- Compared 51 frames outside the revised shots with the prior cut. The mean SSIM after scaling the samples to 480 × 270 was 0.999623.
- Confirmed that the encoded AAC audio and external SRT file are byte-identical to the prior cut.

