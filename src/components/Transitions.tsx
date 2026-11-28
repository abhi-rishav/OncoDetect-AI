import {AbsoluteFill} from 'remotion';
import {ramp, useSeconds} from './Film';

export function SceneVeil({first, last}: {first?: boolean; last?: boolean}) {
  const t = useSeconds();
  // 8-frame reveal from the base plate preserves all storyboard boundaries.
  const shade = 1 - ramp(t, 0, first ? .65 : .27);
  const closing = last ? .98 * ramp(t, 9.74, 10.03) : 0;
  return <AbsoluteFill style={{background:'#061223', opacity:Math.max(shade, closing), pointerEvents:'none'}}/>;
}
