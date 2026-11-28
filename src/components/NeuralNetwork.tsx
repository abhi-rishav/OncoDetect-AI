import {ramp, useSeconds} from './Film';
import {MedicalImage} from './MedicalImage';

const sample = [
  [12,19,24,30,39,45,45,39],
  [17,24,31,39,51,64,66,49],
  [23,34,43,53,73,87,75,55],
  [27,39,49,66,91,98,73,53],
  [28,37,49,66,84,85,68,49],
  [23,31,40,52,62,64,56,44],
  [17,23,32,42,48,49,45,36],
  [12,17,24,34,39,38,33,26],
];

function featureMap(values: number[][], kernel: number[][]) {
  return values.slice(1,-1).map((row,y)=>row.slice(1,-1).map((_,x)=>
    Math.min(100,Math.abs(kernel.reduce((total,k,ky)=>total +
      k.reduce((sum,w,kx)=>sum+w*values[y+ky][x+kx],0),0))/2.8)));
}
const maps = [
  featureMap(sample,[[-1,0,1],[-2,0,2],[-1,0,1]]),
  featureMap(sample,[[-1,-2,-1],[0,0,0],[1,2,1]]),
  featureMap(sample,[[0,-1,0],[-1,4,-1],[0,-1,0]]),
];

function Grid({values, side = 168, hue = 194}: {values:number[][];side?:number;hue?:number}) {
  return <svg width={side} height={side} viewBox={`0 0 ${values[0].length} ${values.length}`} aria-hidden>
    {values.map((row,y)=>row.map((v,x)=><rect key={`${x}-${y}`} x={x} y={y} width={.93} height={.93}
      fill={`hsl(${hue} 39% ${Math.round(13+v*.68)}%)`}/>))}
  </svg>;
}

const cards = ['Medical image','Preprocessing','Deep learning','Suspicious finding','Medical review'];
const description = [
  ['Input mammogram','In training, examples with known findings guide what the network learns.'],
  ['Standardized pixels','Resize the image and scale pixel intensities consistently.'],
  ['Convolutional filters','A filter slides over nearby pixels. Its response forms a feature map.'],
  ['Region flagged for review','The model combines features into patterns that may warrant attention.'],
  ['Radiologist review','The specialist reviews the image and decides whether to request further tests.'],
];

export function NeuralNetwork({marks}: {marks:number[]}) {
  const t = useSeconds();
  const stage = marks.reduce((active,mark,i)=>t>=mark?i:active,0);
  const p = ramp(t,marks[stage],marks[stage]+.45);
  const selection = Math.min(5,Math.floor((t-marks[2])*2.0)) + 1;
  return <>
    <div className="workflow-track">{cards.map((label,i)=><div key={label} className={i===stage?'active':i<stage?'visited':''}>
      <i/><span>{label}</span>
    </div>)}</div>
    <div className="workflow-body" style={{opacity:p*.77+.23}}>
      <div className="workflow-graphic">
        {(stage===0 || stage>=3) && <MedicalImage index={1} style={{width:450,height:450}} flag={stage>=3?ramp(t,marks[3],marks[3]+.6):0}/>}
        {stage===0 && <div className="training-pair">
          <div>Training examples</div>
          <span><i/>Finding present</span><span><i/>Finding absent</span>
        </div>}
        {stage===1 && <div className="feature-strip">
          <MedicalImage index={1} style={{width:335,height:335}}/>
          <span className="visual-arrow">→</span>
          <div><Grid values={sample} side={235}/><div className="feature-label">Pixel intensities</div></div>
        </div>}
        {stage===2 && <div className="feature-strip feature-extraction">
          <div><div className="sample-map">
            <Grid values={sample} side={252}/>
            <svg className="kernel-cursor" viewBox="0 0 8 8"><rect x={Math.max(0, selection-1)} y="2" width="3" height="3" fill="#22d3ee" fillOpacity=".1" stroke="#c0f7ff" strokeWidth=".075"/></svg>
          </div><div className="feature-label">Pixels + sliding filter</div></div>
          <span className="visual-arrow">→</span>
          <div className="feature-map-stack">{maps.map((map,i)=><div key={i}>
            <Grid values={map} side={112} hue={190+29*i}/><span>{['Vertical edges','Horizontal edges','Local contrast'][i]}</span>
          </div>)}</div>
        </div>}
        {stage===3 && <div className="model-output"><span className="dash"/>Flag for review</div>}
        {stage===4 && <div className="review-decision">
          <svg width="100" height="123" viewBox="0 0 100 123" aria-hidden>
            <path d="M4 60h26m0 0V22h55m-55 38v38h55" fill="none" stroke="#668c9e" strokeWidth="3"/>
            <circle cx="30" cy="60" r="6" fill="#49d7e6"/>
          </svg>
          <div><span>Routine screening</span><span>Further assessment</span></div>
        </div>}
      </div>
      <div className="workflow-copy">
        <h3>{description[stage][0]}</h3>
        <p>{description[stage][1]}</p>
        {stage===2 && <div className="note">Illustrative pixel data and filters</div>}
      </div>
    </div>
  </>;
}
