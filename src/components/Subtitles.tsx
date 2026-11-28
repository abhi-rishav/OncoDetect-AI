import {useCurrentFrame} from 'remotion';
import {fps, timing} from '../config/timeline';

export function Subtitles() {
  const current = useCurrentFrame() / fps;
  const caption = timing.cues.find(cue => current >= cue.from && current < cue.to);
  return caption ? <div className="subtitle-wrap"><span className="subtitle">{caption.text}</span></div> : null;
}
