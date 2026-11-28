import {CellVisualization} from '../components/CellVisualization';
import {MedicalImage} from '../components/MedicalImage';
import {Note, Plate, Reveal, ramp, useSeconds} from '../components/Film';
import {beat} from '../config/timeline';

export function Scene02Screening() {
  const t = useSeconds();
  return <Plate className="screening-intro">
    <div className="screening-microscopy">
      <div className="screening-cell-field">
        <CellVisualization elapsed={2+t*.46}/>
      </div>
      <Note>Illustrative microscopy</Note>
    </div>
    <div className="studio-copy">
      <Reveal when={.24} className="eyebrow"><span className="dash"/>Breast cancer screening</Reveal>
      <Reveal when={.48}><h2>Looking closer,<br/>earlier</h2></Reveal>
      <Reveal when={beat('02',1)} className="studio-scan">
        <MedicalImage flag={ramp(t,7.7,8.8)} style={{width:343,height:343}}/>
        <div className="scan-explainer">
          <span className="dash"/>
          <p>Screening looks for signs of disease before symptoms appear.</p>
        </div>
      </Reveal>
    </div>
  </Plate>;
}
