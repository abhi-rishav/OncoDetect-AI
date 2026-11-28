import {MedicalImage} from '../components/MedicalImage';
import {Note, Plate, Reveal, Section, ramp, useSeconds} from '../components/Film';
import {beat} from '../config/timeline';

function BiasDiagram() {
  const t = useSeconds();
  const p = ramp(t,beat('07',1),beat('07',1)+1.3);
  return <svg viewBox="0 0 505 190" width="505" height="190" aria-label="Example where a training dataset contains many more examples from one group">
    <text x="0" y="31" fill="#d8e8ee" fontSize="24">One group</text>
    <text x="0" y="110" fill="#d8e8ee" fontSize="24">Another group</text>
    <path d="M187 0v142" stroke="#49627b" strokeWidth="2"/>
    <rect x="187" y="6" width={293*p} height="31" fill="#52c5d5" rx="3"/>
    <rect x="187" y="85" width={84*p} height="31" fill="#9e8ac5" rx="3"/>
    <text x="0" y="177" fill="#98abbd" fontSize="22">Example representation in training data</text>
  </svg>;
}

export function Scene07Ethics() {
  return <Plate className="ethics">
    <Section label="Limits and ethics" title="Where AI needs safeguards"/>
    <div className="ethics-grid">
      <Reveal when={.3} className="ethics-panel">
        <h3>Missed and false flags</h3>
        <div className="error-pair">
          <div><MedicalImage style={{width:188,height:188}} annotate={false}/><span>Missed cancer</span></div>
          <div><MedicalImage index={2} flag={1} style={{width:188,height:188}} annotate={false}/><span>False alarm</span></div>
        </div>
        <Note>Simulated mammograms</Note>
      </Reveal>
      <Reveal when={beat('07',1)} className="ethics-panel">
        <h3>Training data bias</h3>
        <BiasDiagram/>
      </Reveal>
      <Reveal when={beat('07',2)} className="ethics-panel safeguards">
        <h3>Clinical safeguards</h3>
        <div><b>Validate</b><span>Test performance across patient groups.</span></div>
        <div><b>Protect</b><span>Restrict access to patient images.</span></div>
        <div><b>Review</b><span>Keep clinical decisions with specialists.</span></div>
      </Reveal>
    </div>
    <Note className="edge-note">WHO · Ethics and Governance of Artificial Intelligence for Health</Note>
  </Plate>;
}
