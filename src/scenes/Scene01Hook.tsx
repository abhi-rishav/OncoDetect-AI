import {CellVisualization} from '../components/CellVisualization';
import {Note, Plate, Reveal} from '../components/Film';

export function Scene01Hook() {
  return <Plate>
    <CellVisualization/>
    <div className="hook-grade"/>
    <div className="hook-copy">
      <Reveal when={.62} className="eyebrow"><span className="dash"/>OncoDetect AI</Reveal>
      <Reveal when={1.25}><h1>AI in Early<br/>Cancer Detection</h1></Reveal>
      <Reveal when={2.84} className="tagline">Detect Earlier. Treat Smarter. Improve Lives.</Reveal>
    </div>
    <Note className="edge-note">Illustrative microscopy</Note>
  </Plate>;
}
