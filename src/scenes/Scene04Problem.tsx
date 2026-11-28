import {MedicalImage} from '../components/MedicalImage';
import {Note, Plate, Reveal, ramp, useSeconds} from '../components/Film';
import {beat} from '../config/timeline';

export function Scene04Problem() {
  const t = useSeconds();
  const close = ramp(t,.30,3.55), wide = ramp(t,beat('04',1)+.22,beat('04',1)+1.88);
  const scale = 1 + close*.34 - wide*.40;
  return <Plate className="workstation">
    <div className="workstation-light"/>
    <div className="screen-wall" style={{
      transform:`translate3d(${-68*close+106*wide}px,${-13*close}px,0) scale(${scale})`,
    }}>
      <div className="screen-main">
        <div className="screen-head"><span>Screening mammography</span><span>CC view</span></div>
        <div className="screen-pair">
          <MedicalImage index={0} reverse annotate={false}/>
          <MedicalImage index={1} flag={ramp(t,2.75,3.24)} annotate={false}/>
        </div>
      </div>
      <div className="screen-secondary">
        <div className="screen-head"><span>Reading queue</span></div>
        {[3,0,2].map(i=><MedicalImage key={i} index={i} annotate={false}/>)}
      </div>
    </div>
    <div className="workstation-grade"/>
    <div className="story-copy">
      <Reveal when={.18} className="eyebrow"><span className="dash"/>The screening challenge</Reveal>
      <Reveal when={.46}><h2>A small finding in a busy reading queue</h2></Reveal>
      <Reveal when={2.7}><p>Dense tissue can obscure a small mass.</p></Reveal>
    </div>
    <Note className="edge-note">Simulated mammograms</Note>
  </Plate>;
}
