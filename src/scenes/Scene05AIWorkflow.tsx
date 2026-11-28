import {Plate, Section} from '../components/Film';
import {NeuralNetwork} from '../components/NeuralNetwork';
import {beat} from '../config/timeline';

export function Scene05AIWorkflow() {
  return <Plate className="workflow">
    <Section label="Deep learning" title="From pixels to a second look"/>
    <NeuralNetwork marks={[.14,...[1,2,3,4].map(i=>beat('05',i))]}/>
  </Plate>;
}
