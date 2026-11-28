import {CellVisualization} from '../components/CellVisualization';
import {MedicalImage} from '../components/MedicalImage';
import {Plate, Reveal, ramp, useSeconds} from '../components/Film';
import {mainReferences} from '../config/research';

export function Scene08Conclusion() {
  const t = useSeconds();
  const dissolve = ramp(t,5.18,5.67);
  return <Plate className="closing">
    <div className="closing-summary" style={{opacity:1-dissolve}}>
      <div className="closing-scan" style={{transform:`translateY(${12-12*ramp(t,0,5.67)}px)`}}>
        <MedicalImage flag={ramp(t,1.2,2.3)} style={{width:640,height:640}}/>
      </div>
      <div className="closing-copy">
        <Reveal when={.24} className="eyebrow"><span className="dash"/>OncoDetect AI</Reveal>
        <Reveal when={.64}><h2>Artificial Intelligence<br/><span>+ Human Expertise</span></h2></Reveal>
      </div>
    </div>
    <div className="end-card" style={{opacity:dissolve}}>
      <CellVisualization elapsed={t}/>
      <div className="credit-grade"/>
      <div className="credits">
        <div className="eyebrow"><span className="dash"/>OncoDetect AI</div>
        <h2>Principal references</h2>
        <div className="bibliography">
          {mainReferences.map(([author,title])=><div key={author}><b>{author}</b><span>{title}</span></div>)}
        </div>
      </div>
      <div className="note edge-note">Illustrative microscopy</div>
    </div>
  </Plate>;
}
