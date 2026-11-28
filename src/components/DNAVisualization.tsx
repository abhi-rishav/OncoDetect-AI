import {useSeconds} from './Film';

export function DNAVisualization() {
  const t = useSeconds();
  const steps = Array.from({length:24},(_,i) => {
    const angle = i*.52 + t*.72;
    return {y:38+25*i, ax:420+135*Math.sin(angle), bx:420-135*Math.sin(angle), depth:Math.cos(angle)};
  });
  return <svg width="880" height="655" viewBox="0 0 880 655" role="img" aria-label="Conceptual DNA double helix with one highlighted base pair">
    {steps.map(({ax,bx,y,depth},i) => <g key={i} opacity={i===11 ? 1 : .48+.37*Math.abs(depth)}>
      <path d={`M${ax} ${y}H${bx}`} stroke={i===11?'#e79297':'#6e99ca'} strokeWidth={i===11?8:5}/>
      {[ax,bx].map((x,j) => <circle key={j} cx={x} cy={y} r={7+2*depth*(j===0?1:-1)} fill={i===11?'#f3abb0':j===0?'#51d9e9':'#a78bfa'}/>)}
    </g>)}
    {['ax','bx'].map((key,j)=><polyline key={key} points={steps.map(step=>`${step[key as 'ax'|'bx']},${step.y}`).join(' ')}
      fill="none" stroke={j===0?'#51d9e9':'#a78bfa'} strokeWidth="5" opacity=".74" strokeLinejoin="round"/>)}
    <path d={`M${Math.max(steps[11].ax,steps[11].bx)+7} ${steps[11].y}H624L666 271H803`} fill="none" stroke="#e79297" strokeWidth="2" opacity=".9"/>
    <text x="802" y="251" textAnchor="end" fill="#ffd2d5" fontSize="28">Altered base pair</text>
  </svg>;
}
