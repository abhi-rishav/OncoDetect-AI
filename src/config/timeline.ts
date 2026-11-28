import production from './production.json';
import sync from './sync.json';

export const {fps, width, height, scenes} = production;
export const duration = scenes.at(-1)!.to * fps;
export const timing = sync as {
  cues: {from: number; to: number; text: string}[];
  lines: Record<string, {from: number; to: number; text: string}[]>;
};
export const beat = (id: string, index: number) => timing.lines[id]?.[index]?.from ?? 0;
