import {readFile, writeFile, access} from 'node:fs/promises';
import {spawnSync} from 'node:child_process';
import * as ort from 'onnxruntime-node';

const mode = process.env.AVATAR_MODE || 'neural';
const config = 'src/config/media.json';
const media = JSON.parse(await readFile(config, 'utf8'));
const presenterScenes = ['02', '08'];
if (!['neural', 'supplied', 'preview'].includes(mode)) throw new Error('Invalid AVATAR_MODE.');

function python(...args) {
  const process = spawnSync('python3', ['scripts/avatar_frames.py', ...args], {stdio:'inherit'});
  if (process.status !== 0) throw new Error(`Avatar preprocessing or encoding failed (${process.status}).`);
}

async function renderPresenter(session, id, engine) {
  const edtalk = engine === 'edtalk';
  const size = edtalk ? 256 : 96;
  const plane = size*size;
  const channels = edtalk ? 3 : 6;
  const melSize = 80*16;
  python('prepare', id, engine);
  const [face, audio, activity] = await Promise.all([
    readFile('.cache/avatar/face.f32'),
    readFile(`.cache/avatar/mel-${id}.f32`),
    readFile(`.cache/avatar/active-${id}.bin`),
  ]);
  const crop = new Float32Array(face.buffer, face.byteOffset, face.length/4);
  const mel = new Float32Array(audio.buffer, audio.byteOffset, audio.length/4);
  const target = new ort.Tensor('float32', crop, [1,channels,size,size]);
  const weight = new ort.Tensor('float32', Float32Array.of(.57), [1]);
  const output = Buffer.alloc(activity.length*plane*3);
  for (let i=0; i<activity.length; i++) {
    if (!activity[i]) continue;
    const source = new ort.Tensor('float32', mel.subarray(i*melSize,(i+1)*melSize), [1,1,80,16]);
    const prediction = await session.run(edtalk ? {source,target,weight} : {source,target});
    const result = prediction.output.data;
    for (let p=0; p<plane; p++) {
      for (let channel=0; channel<3; channel++) {
        const modelChannel = edtalk ? channel : 2-channel;
        output[(i*plane+p)*3+channel] = Math.round(Math.max(0,Math.min(1,result[modelChannel*plane+p]))*255);
      }
    }
  }
  await writeFile(`.cache/avatar/lips-${id}.rgb`, output);
  python('compose', id, engine);
}

if (mode === 'neural') {
  const engine = process.env.AVATAR_ENGINE || (process.env.WAV2LIP_MODEL ? 'wav2lip' : 'edtalk');
  if (!['edtalk','wav2lip'].includes(engine)) throw new Error('Invalid AVATAR_ENGINE.');
  const model = engine === 'edtalk' ?
    process.env.EDTALK_MODEL || '.cache/models/edtalk_256.onnx' :
    process.env.WAV2LIP_MODEL || '.cache/models/wav2lip_gan_96.onnx';
  await access(model);
  const session = await ort.InferenceSession.create(model, {executionProviders:['cpu'], intraOpNumThreads:5});
  try {
    for (const id of presenterScenes) await renderPresenter(session, id, engine);
  } finally {
    await session.release();
  }
} else if (mode === 'supplied') {
  for (const id of presenterScenes) await access(`public/avatar/presenter-${id}.mp4`);
}
await writeFile(config, JSON.stringify({...media, avatar:mode},null,2)+'\n');
