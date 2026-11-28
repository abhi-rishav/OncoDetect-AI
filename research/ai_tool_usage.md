# AI production record

**29 November 2026**

The release cut uses the recorded narration over microscopy and simulated mammograms in the introduction and conclusion. The ImageGen and facial-animation work below documents earlier versions.

- Codex used the supplied capstone brief to draft the script and implement the production pipeline. Sources and numerical endpoints were checked against WHO, NCI and the original MASAI publications.
- Built-in OpenAI ImageGen created the fictional presenter portraits. For the final revision, a reference-based age adjustment was followed by a new portrait with a visibly younger adult look and the styling of an early-career science correspondent. The selected portrait is saved to public/avatar/presenter.png. The earlier presenter cut disclosed the AI-generated science presenter in both appearances.
- Kokoro-82M v1.0 ONNX used its supplied af_heart voice. Inference ran locally for all dialogue. The script spells MASAI as “Mah-sigh” in the synthesis input and retains the acronym in captions. Per-scene speech rates have light adjustments and cue boundaries come from the rendered waveforms.
- The earlier cut used Wav2Lip GAN. The final animation pass compared it with the 256-pixel EDTalk ONNX model and selected EDTalk for its clearer lip and tooth detail in the sampled frames. Speech timing drives the motion with short settling ramps around pauses. The composite matches skin color near the mouth and smooths small frame changes. Separate eyelid motion, phrase-driven brow changes and slight nods animate the original portrait.
- The film’s microscopic tissue, scan phantoms, diagrams and audio bed were generated with code. There was no medical patient input and no hosted inference or paid API call.

## Original ImageGen prompt

> Generate a single photorealistic documentary still, a fictional adult woman science communicator (approximately 38 years old, medium brown South Asian complexion, short dark shoulder-length hair tucked back on one side, simple charcoal blazer over dark teal top). Original invented face, no resemblance intended to real people, no white coat. Medium close-up, shoulders visible, looking directly straight into the lens, both symmetric eyes and entire face clearly visible near the horizontal center and upper middle, closed lips at rest, calm engaged expression, minimal makeup. She sits in a subdued midnight navy scientific documentary studio with a defocused muted cyan practical light in the background, editorial interview cinematography, natural flattering soft key illumination, balanced skin tones, realistic skin texture, very little visual clutter. Static camera at eye level, 4:3 or square framing, no pose tilt or obstructions over the face. No lettering, no logos, no symbols, no glasses. This image is an asset for a locally animated original AI presenter.

## Revised ImageGen prompt

> Create a photorealistic 4:3 landscape medium close-up video plate of a fictional adult woman science correspondent in her mid-30s for a serious documentary about cancer screening. Give her a naturally beautiful, striking yet approachable face, warm attentive brown eyes, softly styled shoulder-length dark hair neatly tucked behind both cheeks, natural editorial makeup, and a poised, friendly closed-mouth expression. Style her in a precisely tailored dark slate blazer and a modest muted teal top. She should look like an experienced public science communicator on a well-produced educational broadcast. Centered in frame with even shoulders, journalist posture, head perfectly upright in a nearly straight-on view and making direct eye contact with the lens. Compose the portrait from the mid-chest up, with full head visible and some headroom. Keep her whole mouth, eyes, cheek contours and chin clearly visible, lips gently touching at rest, no teeth visible, no hair touching her cheeks or lower face, no glasses. Midnight navy scientific broadcast studio, soft teal practical light out of focus at frame left, cool navy along the side edges and restrained filming depth of field. Light the face softly from the front with subtle warm tonal modeling and realistic human skin texture. Original invented identity, no logos, badges, white coat, text or graphic overlays. This image will be locally animated for speech, so use straightforward frontal perspective with even light across the mouth.

## Younger presenter test prompt

> Edit the supplied portrait of our fictional science correspondent into a recognizably younger adult version of the same invented character, about 24–26 years old, poised and believable as a public science presenter. Make the beauty treatment subtle and tasteful: youthful facial softness and natural skin texture, expressive warm brown eyes, a gentle confident closed-lip smile, fresh editorial makeup, and neatly styled soft shoulder-length dark hair brushed clear of her cheeks. Keep the science-broadcast wardrobe, tailored slate blazer and modest teal blouse. Preserve the existing 4:3 studio plate, centered mid-chest framing, calm posture and direct eye contact, with a little headroom and a fully visible head. Keep the midnight blue studio and defocused teal practical light, with a soft flattering frontal key and realistic shadows. For subsequent lip animation, keep the head upright and strictly front-facing, the mouth centered and unobstructed, lips gently together, and all facial landmarks close to their positions in the source. No text or logos. Photorealistic educational documentary footage, professional and approachable.

## Final younger presenter prompt

> Create a new fictional 25-year-old adult woman who is the on-camera science correspondent for a premium university documentary. Make a fresh face with an unmistakably young-adult, polished broadcast look: bright dark-hazel eyes with soft catchlights, a softly oval face, gently shaped brows, a poised subtle closed-mouth smile and natural radiant skin with real texture. Neatly styled shoulder-length rich chestnut hair with a modern soft side part, carefully swept away from both cheeks and one side loosely tucked behind the ear. Tasteful editorial makeup and a tailored midnight-slate blazer over a modest, clean light-slate blue crew-neck blouse. Aim for a naturally beautiful, elegant and warm young adult professional with the composed presence of an early-career science journalist. Photoreal cinematic portrait, 4:3 landscape, centered mid-chest framing with the whole head in view and modest headroom. Both eyes level and looking into the camera, face fully front-facing, both lip corners and chin visible, relaxed lips gently together. Navy broadcast studio with muted teal practical lighting, gently defocused background, soft frontal key and realistic skin detail. Balanced framing to support audio-driven animation. No glasses, logos, lettering, titles, white coat, credentials badges or resemblance to any real person.

## Reproducibility

| Input | SHA-256 |
| --- | --- |
| Final presenter portrait PNG | 3c6e0e3ab482e040eb3cc134ab8379d9539ad3682b8134836006d358f8fd44ea |
| Kokoro v1.0 q8 ONNX | fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478 |
| EDTalk 256 ONNX | c4dd933458814f280b9b4b94a6d6bd73a103ce8db9a531542831327c0a14d43e |
| Earlier Wav2Lip GAN 96 ONNX | 8e804de2ae264fdfad607339846dabcc728d84191e2fc3433b156c40c83f906c |

The build was exercised on macOS arm64 with Node.js 20.20.2, Python 3.14.6, Remotion 4.0.443, ONNX Runtime 1.21.0 and FFmpeg 8.0.1. The manifests record the pinned dependencies.
