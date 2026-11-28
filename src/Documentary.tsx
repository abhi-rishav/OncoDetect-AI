import {AbsoluteFill, Audio, Sequence, staticFile} from 'remotion';
import {fps, scenes} from './config/timeline';
import {Subtitles} from './components/Subtitles';
import {SceneVeil} from './components/Transitions';
import {Scene01Hook} from './scenes/Scene01Hook';
import {Scene02Screening} from './scenes/Scene02Screening';
import {Scene03CancerBiology} from './scenes/Scene03CancerBiology';
import {Scene04Problem} from './scenes/Scene04Problem';
import {Scene05AIWorkflow} from './scenes/Scene05AIWorkflow';
import {Scene06ClinicalTrial} from './scenes/Scene06ClinicalTrial';
import {Scene07Ethics} from './scenes/Scene07Ethics';
import {Scene08Conclusion} from './scenes/Scene08Conclusion';
import media from './config/media.json';

const sceneComponents = [Scene01Hook, Scene02Screening, Scene03CancerBiology, Scene04Problem,
  Scene05AIWorkflow, Scene06ClinicalTrial, Scene07Ethics, Scene08Conclusion];

export function Documentary() {
  return <AbsoluteFill className="film">
    {scenes.map((scene,index) => {
      const Scene = sceneComponents[index];
      return <Sequence key={scene.id} name={scene.name} from={scene.from*fps} durationInFrames={(scene.to-scene.from)*fps}>
        <Scene/>
        <SceneVeil first={index===0} last={index===7}/>
      </Sequence>;
    })}
    {media.audio && <Audio src={staticFile('audio/master.wav')}/>}
    <Subtitles/>
  </AbsoluteFill>;
}
