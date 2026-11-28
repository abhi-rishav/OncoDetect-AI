import {useMemo} from 'react';
import {Img, staticFile} from 'remotion';
import {PerspectiveCamera, Vector3} from 'three';
import {ramp, useSeconds} from './Film';

type Cell = {x:number;y:number;z:number;radius:number;file:string;rotation:number;alpha?:number;birth?:number};
const cells: Cell[] = [
  {x:-5.6,y:2.4,z:2.5,radius:2.6,file:'cell-soft',rotation:38,alpha:.40},
  {x:-5.1,y:-3.1,z:4.4,radius:2.4,file:'cell-soft',rotation:94,alpha:.42},
  {x:4.1,y:2.7,z:1.8,radius:1.56,file:'cell-0',rotation:45,alpha:.74},
  {x:6,y:-1.7,z:4.2,radius:2.30,file:'cell-soft',rotation:-35,alpha:.58},
  {x:2.8,y:-2.4,z:.8,radius:1.68,file:'cell-2',rotation:24,alpha:.79},
  {x:0,y:2.9,z:-2.2,radius:1.56,file:'cell-1',rotation:78,alpha:.5},
  {x:3.9,y:.50,z:2.7,radius:1.66,file:'abnormal-1',rotation:-24},
  {x:2.35,y:-.30,z:3.3,radius:1.31,file:'abnormal-0',rotation:38},
  {x:4.85,y:-.66,z:2.6,radius:1.42,file:'abnormal-0',rotation:84},
  {x:1.40,y:1.24,z:1.7,radius:1.0,file:'cell-1',rotation:-20,alpha:.69},
  {x:.39,y:-1.32,z:-1,radius:1.24,file:'cell-2',rotation:28,alpha:.6},
  {x:-3.6,y:.8,z:-2.2,radius:1.32,file:'cell-1',rotation:48,alpha:.56},
];
const cluster = Array.from({length:11}, (_,i):Cell => {
  const angle = i * 2.399963;
  const radius = Math.sqrt(i) * .53;
  return {x:2.55+Math.cos(angle)*radius,y:-.02+Math.sin(angle)*radius,z:1.8-i*.18,
    radius:.72+Math.cos(i*4)*.13,file:`abnormal-${i%2}`,rotation:angle*35,birth:i*.29};
});
function randomList(seed: number, count: number) {
  return Array.from({length:count}, () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  });
}
const dust = randomList(2179, 270);

export function CellVisualization({kind = 'field', elapsed}: {kind?:'field'|'division'|'cluster'; elapsed?:number}) {
  const t = useSeconds();
  const local = elapsed ?? t;
  const camera = useMemo(() => new PerspectiveCamera(41, 1920/1080, .1, 80), []);
  camera.position.set(Math.sin(local*.32)*.35+.18, .10*Math.cos(local*.44), 11.6 - Math.min(local,9)*.23);
  camera.lookAt(.20+local*.033,0,0);
  camera.updateMatrixWorld();
  const division = ramp(local, .25, 3.0);
  const group = kind === 'field' ? cells : kind === 'division' ? [
    ...cells.filter(c => c.file === 'cell-soft'),
    {x:2.5-division*1.02,y:.10,z:2.85,radius:1.65-division*.36,file:'cell-1',rotation:-24},
    {x:2.5+division*1.02,y:.10,z:2.95,radius:1.53-division*.29,file:'cell-0',rotation:12,alpha:division},
  ] : [...cells.filter(c => c.file.startsWith('cell')), ...cluster];
  const project = (x:number,y:number,z:number) => {
    const v = new Vector3(x,y,z).project(camera);
    return [(v.x+1)*960,(1-v.y)*540];
  };
  return <div className="microscope">
    <svg viewBox="0 0 1920 1080" className="dust">{Array.from({length:dust.length/3},(_,i) => {
      const drop = dust.slice(i*3,i*3+3);
      const [x,y] = project((drop[0]-.5)*25+local*.08,(drop[1]-.5)*14+Math.sin(local*.55+i)*.07,-7+9*drop[2]);
      return <circle key={i} cx={x} cy={y} r={.7+drop[2]*3.5} fill="#87d7e5" opacity={.09+.19*drop[2]}/>;
    })}</svg>
    {[...group].sort((a,b)=>a.z-b.z).map((cell,i)=>{
      const birth = cell.birth === undefined ? 1 : ramp(local,cell.birth,cell.birth+.57);
      const [x,y] = project(cell.x+Math.sin(local*.75+i)*.09,cell.y+Math.cos(local*.61+i)*.085,cell.z);
      const [edge] = project(cell.x+cell.radius*(.6+.4*birth),cell.y,cell.z);
      const diameter = 2*Math.abs(edge-x);
      return <Img key={i} src={staticFile(`images/${cell.file}.webp`)} style={{
        position:'absolute',width:diameter,height:diameter,left:x-diameter/2,top:y-diameter/2,
        transform:`rotate(${cell.rotation+local*(i%2 ? .9 : -.72)}deg)`,
        opacity:birth*(cell.alpha??1),
      }}/>;
    })}
    <div className="micro-vignette"/>
  </div>;
}
