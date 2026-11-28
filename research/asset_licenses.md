# Asset provenance and licenses

| Asset | Provenance |
| --- | --- |
| Archived fictional presenter portrait | Made for this project with built-in OpenAI ImageGen. The portrait is included at public/avatar/presenter.png. The [AI production record](ai_tool_usage.md) contains the prompt. |
| Archived presenter video | The original portrait is animated locally with EDTalk 256 and production-specific compositing and expression code. Tan S, Ji B, Bi M, Pan Y. *EDTalk: Efficient Disentanglement for Emotional Talking Head Synthesis*. ECCV 2024. The authors’ repository and ONNX distributor identify Apache 2.0 for EDTalk. The earlier Wav2Lip engine is available under its academic, research and personal-use terms. [EDTalk](https://github.com/tanshuai0219/EDTalk) · [ONNX release](https://github.com/facefusion/facefusion-assets/releases/tag/models-3.3.0) · [Wav2Lip](https://github.com/Rudrabha/Wav2Lip) |
| Narration | Kokoro-82M v1.0 ONNX, voice af_heart. The model and voice are distributed under Apache 2.0. [Model card](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX) · [Original Kokoro model](https://huggingface.co/hexgrad/Kokoro-82M) |
| Microscopy, simulated mammograms and diagrams | Original procedural assets, SVG and CSS authored for this production. The simulated mammograms use synthetic intensity fields, fibers and a scripted finding. There is no clinical image dataset. |
| Score and sound effects | Original deterministic digital synthesis in prepare_audio.py. The project uses no sampled music or commercial recordings. |
| Inter and Manrope | Self-hosted Fontsource packages. Both typefaces use the SIL Open Font License 1.1. [Inter](https://github.com/rsms/inter) · [Manrope](https://github.com/sharanda/manrope) |
| Study chart | Original chart constructed from numerical results published by Hernström et al. The study is CC BY 4.0. [2025 study](https://pubmed.ncbi.nlm.nih.gov/39904652/) |

Remotion uses the Remotion license. Third-party code is installed from the package and Python manifests and retains its own license. [Remotion license FAQ](https://www.remotion.dev/docs/license/faq)
