import {execFileSync} from 'node:child_process';
import {existsSync} from 'node:fs';
import {mkdtemp, mkdir, readFile, rm} from 'node:fs/promises';
import {tmpdir, availableParallelism} from 'node:os';
import {join,resolve} from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderMedia, renderStill, selectComposition} from '@remotion/renderer';

const args = new Set(process.argv.slice(2));
const fourK = args.has('--4k');
const stills = args.has('--stills');
const full = args.has('--with-review');
const media = JSON.parse(await readFile('src/config/media.json','utf8'));
const production = JSON.parse(await readFile('src/config/production.json','utf8'));
const duration = production.scenes.at(-1).to;
if (!media.audio && !stills) throw new Error('Run npm run narration, npm run captions and npm run audio before rendering.');
const macChrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const browserExecutable = process.env.CHROME_EXECUTABLE || (existsSync(macChrome) ? macChrome : undefined);
const chromiumOptions = {enableMultiProcessOnLinux:true};
const concurrency = Number(process.env.RENDER_CONCURRENCY || Math.min(8, Math.max(2,availableParallelism()-2)));
const scratch = await mkdtemp(join(tmpdir(),'oncodetect-render-'));
const dest = resolve('output');
await mkdir(join(dest,'review'),{recursive:true});
let browser;
try {
  const serveUrl = await bundle({entryPoint:resolve('src/index.ts'),outDir:join(scratch,'bundle')});
  browser = await openBrowser('chrome',{browserExecutable,chromiumOptions,logLevel:'warn'});
  const inputs = {serveUrl,puppeteerInstance:browser,logLevel:'warn'};
  const composition = await selectComposition({...inputs,id:'OncoDetectAI'});
  const still = (time,file,scale=1) => renderStill({...inputs,composition,frame:Math.round(time*production.fps),
    imageFormat:'png',output:join(dest,file),scale});
  await still(6.97,'thumbnail.png');
  if (stills || full) {
    for (const [time,label] of [
      [4.15,'01-hook'],[13.2,'02-introduction'],[22.7,'03a-division'],[25.5,'03b-dna'],[33.8,'03c-tumor'],
      [41.7,'04a-finding'],[46.3,'04b-queue'],[52.3,'05a-training'],[57.9,'05b-pixels'],[62.3,'05c-filters'],
      [66.4,'05d-flag'],[70.8,'05e-review'],[90.9,'06-trial'],[102.7,'07a-training-bias'],
      [108.65,'07b-safeguards'],[112.9,'08a-conclusion'],[117.4,'08b-references'],
    ]) await still(time,`review/${label}.png`,.5);
    console.log('Rendered 17 review frames and the Full HD thumbnail.');
  }
  if (!stills) {
    const raw = join(scratch,'picture.mp4');
    const scale = fourK ? 2 : 1;
    let last = -10;
    await renderMedia({...inputs,composition,outputLocation:raw,codec:'h264',pixelFormat:'yuv420p',
      colorSpace:'bt709',x264Preset:'fast',crf:17,scale,muted:true,concurrency,imageFormat:'jpeg',jpegQuality:93,
      offthreadVideoCacheSizeInBytes:384*1024**2,timeoutInMilliseconds:90000,
      onProgress:({progress,renderedFrames})=>{
        const percent = Math.floor(progress*100);
        if (percent >= last+10 || (percent===100 && last!==100)) {
          console.log(`Render ${percent}% (${renderedFrames}/${composition.durationInFrames} frames)`);
          last=percent;
        }
      },
    });
    const target = join(dest,`OncoDetect_AI_${fourK?'4K':'1080p'}.mp4`);
    execFileSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-i',raw,'-i','public/audio/master.wav',
      '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000',
      '-t',String(duration),'-movflags','+faststart','-metadata','title=AI in Early Cancer Detection',
      '-metadata','artist=OncoDetect AI','-metadata:s:a:0','language=eng',target],{stdio:'inherit'});
    console.log(`Exported ${target}`);
  }
} finally {
  if (browser) await browser.close({silent:true});
  await rm(scratch,{force:true,recursive:true});
}
