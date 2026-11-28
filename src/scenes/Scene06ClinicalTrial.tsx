import {DataChart} from '../components/DataChart';
import {Note, Plate, Reveal, Section} from '../components/Film';
import {beat} from '../config/timeline';
import {masai} from '../config/research';

export function Scene06ClinicalTrial() {
  return <Plate className="trial">
    <Section label="Randomized breast screening trial" title="MASAI Trial — Sweden, 2025"/>
    <div className="trial-grid">
      <DataChart marks={[beat('06',1)+1.10,beat('06',2)+1.18]}/>
      <div className="outcomes">
        <Reveal when={.43} className="stat"><strong>{masai.participants}</strong><span>participants randomized</span></Reveal>
        <Reveal when={beat('06',3)+1.10} className="stat"><strong>{masai.higherDetection}</strong><span>higher cancer detection rate</span></Reveal>
        <Reveal when={beat('06',3)+3.55} className="stat"><strong>{masai.fewerReadings}</strong><span>lower screen-reading workload</span></Reveal>
      </div>
    </div>
    <Note className="trial-source">{masai.citation}</Note>
    <Reveal when={beat('06',4)} className="mortality-note">Mortality benefit remains unproven.</Reveal>
  </Plate>;
}
