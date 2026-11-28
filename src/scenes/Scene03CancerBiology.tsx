import {CellVisualization} from '../components/CellVisualization';
import {DNAVisualization} from '../components/DNAVisualization';
import {Note, Plate, ramp, useSeconds} from '../components/Film';
import {beat} from '../config/timeline';

const phases = [
  {title:'Regulated cell division', body:'Signals help control when a healthy cell divides.'},
  {title:'DNA changes', body:'Certain changes can disrupt how a cell responds to growth signals.'},
  {title:'Abnormal cell growth', body:'When growth controls fail, abnormal cells can keep dividing.'},
  {title:'Tumor formation', body:'A growing mass can invade nearby tissue. Some cancer cells spread farther.'},
];

export function Scene03CancerBiology() {
  const t = useSeconds();
  const change = beat('03',1)+.12;
  const growth = beat('03',2)+.12;
  const tumor = beat('03',3)+.12;
  const phase = t < change ? 0 : t < growth ? 1 : t < tumor ? 2 : 3;
  const stageStart = [0,change,growth,tumor][phase];
  const p = ramp(t,stageStart,stageStart+.46);
  return <Plate className={phase===1 ? 'dna-plate' : ''}>
    {phase===1 ? <div className="dna-stage" style={{opacity:p}}><DNAVisualization/></div> :
      <CellVisualization kind={phase===0?'division':'cluster'} elapsed={phase>=2?t-growth:t}/>}
    <div className="biology-grade"/>
    <div className="story-copy">
      <div className="eyebrow"><span className="dash"/>The biology of cancer</div>
      <div style={{opacity:p,transform:`translateY(${16*(1-p)}px)`}}>
        <h2>{phases[phase].title}</h2>
        <p>{phases[phase].body}</p>
      </div>
      <div className="phase-markers">{phases.map(({title},i)=><i key={title} className={i<=phase?'filled':''}/>)}</div>
    </div>
    <Note className="edge-note">{phase===1?'Illustrative DNA model':'Illustrative microscopy'}</Note>
  </Plate>;
}
