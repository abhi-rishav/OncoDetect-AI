import {Img, staticFile} from 'remotion';
import type {CSSProperties} from 'react';
import {Note} from './Film';

export function MedicalImage({index = 1, flag = 0, reverse = false, style, annotate = true}: {
  index?: number; flag?: number; reverse?: boolean; style?: CSSProperties; annotate?: boolean;
}) {
  return <div className="medical-image" style={style}>
    <div className="radiograph" style={{transform:reverse ? 'scaleX(-1)' : undefined}}>
      <Img src={staticFile(`images/scan-${index}.webp`)} style={{width:'100%', height:'100%', display:'block'}}/>
      {flag > 0 && <svg viewBox="0 0 100 100" className="roi" style={{opacity:flag}}>
        <circle cx="59" cy="47.5" r={9 - flag * 1.8} fill="none" stroke="#ef9a9f" strokeWidth=".64" strokeDasharray="2 1.35"/>
        <path d="M66 45 L77 35 H91" fill="none" stroke="#ef9a9f" strokeWidth=".35"/>
      </svg>}
    </div>
    {annotate && <Note>Simulated mammogram</Note>}
  </div>;
}
