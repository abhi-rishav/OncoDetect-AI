import {readFile, mkdir} from 'node:fs/promises';
import {resolve} from 'node:path';
import {KokoroTTS} from 'kokoro-js';
import {env} from '@huggingface/transformers';

const project = JSON.parse(await readFile('src/config/production.json', 'utf8'));
env.localModelPath = resolve(process.env.KOKORO_CACHE || '.cache/kokoro') + '/';
env.allowRemoteModels = false;
env.useFSCache = false;
env.backends.onnx.wasm.numThreads = 2;
const tts = await KokoroTTS.from_pretrained('onnx-community/Kokoro-82M-v1.0-ONNX', {dtype:'q8', device:'cpu'});
const voice = process.env.TTS_VOICE || 'af_heart';
const speed = Number(process.env.TTS_SPEED || '0.98');
if (!Number.isFinite(speed) || speed < 0.8 || speed > 1.15) {
  throw new Error('TTS_SPEED must be between 0.8 and 1.15.');
}
await mkdir('.cache/lines', {recursive:true});
for (const scene of project.scenes) {
  for (const [i, line] of scene.lines.entries()) {
    // Spell out ambiguous pronunciations in the synthesis input only.
    const spoken = line.replace(/MASAI/g, 'Mah-sigh').replace(/’/g, "'");
    const audio = await tts.generate(spoken, {voice, speed:process.env.TTS_SPEED ? speed : (scene.speed ?? speed)});
    await audio.save(`.cache/lines/${scene.id}-${i}.wav`);
  }
  console.log(`Neural narration generated for scene ${scene.id}.`);
}
