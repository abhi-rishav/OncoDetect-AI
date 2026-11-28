import {masai} from '../config/research';
import {ramp, useSeconds} from './Film';

export function DataChart({marks}: {marks:[number,number]}) {
  const t = useSeconds();
  const start = 32, end = 990, unit = (end-start)/8;
  return <svg className="data-chart" width="1100" height="550" viewBox="0 0 1100 550"
    role="img" aria-label="Zero-based bar chart. Conventional screening 5.0, AI-supported screening 6.4 cancers per 1,000 screened participants.">
    <text x={start} y="42" className="chart-unit">Cancers detected per 1,000 screened participants</text>
    {[0,2,4,6,8].map(value=><g key={value}>
      <line x1={start+unit*value} x2={start+unit*value} y1="88" y2="446" stroke={value===0?'#77a3b5':'#2b4357'} strokeWidth={value===0?2:1}/>
      <text x={start+unit*value} y="487" textAnchor="middle" className="chart-tick">{value}</text>
    </g>)}
    {masai.rates.map(({label,value,color},i)=>{
      const y = 118+i*158;
      const p = ramp(t,marks[i],marks[i]+1.1);
      return <g key={label}>
        <text x={start+4} y={y+25} className="chart-label">{label}</text>
        <rect x={start} y={y+45} width={unit*8} height="53" fill="#142a3e" rx="3"/>
        <rect x={start} y={y+45} width={unit*value*p} height="53" fill={color} rx="3"/>
        <text x={start+unit*value*p+17} y={y+87} className="chart-number" fill={color} opacity={ramp(p,.63,.91)}>{value.toFixed(1)}</text>
      </g>;
    })}
    <line x1={start} x2={end} y1="446" y2="446" stroke="#77a3b5" strokeWidth="2"/>
  </svg>;
}
