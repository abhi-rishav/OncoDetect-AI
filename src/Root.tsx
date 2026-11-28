import {Composition} from 'remotion';
import {Documentary} from './Documentary';
import {duration, fps, width, height} from './config/timeline';
import '@fontsource-variable/inter';
import '@fontsource-variable/manrope';
import './film.css';

export const Root = () => <Composition id="OncoDetectAI" component={Documentary} durationInFrames={duration} fps={fps} width={width} height={height}/>;
