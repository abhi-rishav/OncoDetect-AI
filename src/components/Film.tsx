import type {CSSProperties, ReactNode} from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';

export function useSeconds() {
  return useCurrentFrame() / useVideoConfig().fps;
}

export function ramp(t: number, a: number, b: number) {
  return interpolate(t, [a, b], [0, 1], {
    extrapolateLeft:'clamp', extrapolateRight:'clamp', easing:Easing.bezier(.25,.65,.28,1),
  });
}

export function Reveal({when = 0, children, className, style}: {
  when?: number; children: ReactNode; className?: string; style?: CSSProperties;
}) {
  const p = ramp(useSeconds(), when, when + .52);
  return <div className={className} style={{...style, opacity:p, transform:`translateY(${19*(1-p)}px)`}}>{children}</div>;
}

export const Section = ({label, title}: {label: string; title: string}) => (
  <header className="section"><div className="eyebrow"><span className="dash"/>{label}</div><h2>{title}</h2></header>
);

export function Plate({children, className = ''}: {children: ReactNode; className?: string}) {
  return <AbsoluteFill className={`plate ${className}`}>{children}</AbsoluteFill>;
}

export function Note({children, className = ''}: {children: ReactNode; className?: string}) {
  return <div className={`note ${className}`}>{children}</div>;
}
