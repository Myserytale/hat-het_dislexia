import React, { useEffect, useState } from 'react';

const PARTICLES = [
  { x: '-46vw', y: '-18vh', r: '-35deg', delay: '0ms', color: '#F59E0B' },
  { x: '-38vw', y: '-28vh', r: '25deg', delay: '40ms', color: '#10B981' },
  { x: '-30vw', y: '-12vh', r: '70deg', delay: '80ms', color: '#60A5FA' },
  { x: '-22vw', y: '-32vh', r: '-55deg', delay: '20ms', color: '#F472B6' },
  { x: '-14vw', y: '-16vh', r: '110deg', delay: '100ms', color: '#A78BFA' },
  { x: '-6vw', y: '-30vh', r: '-10deg', delay: '60ms', color: '#FACC15' },
  { x: '2vw', y: '-20vh', r: '45deg', delay: '110ms', color: '#FB7185' },
  { x: '10vw', y: '-34vh', r: '-70deg', delay: '30ms', color: '#34D399' },
  { x: '18vw', y: '-14vh', r: '130deg', delay: '90ms', color: '#38BDF8' },
  { x: '26vw', y: '-26vh', r: '-20deg', delay: '50ms', color: '#F59E0B' },
  { x: '34vw', y: '-17vh', r: '80deg', delay: '120ms', color: '#C084FC' },
  { x: '42vw', y: '-29vh', r: '-100deg', delay: '70ms', color: '#F472B6' },
];

export default function SuccessCelebration({ message = 'Foarte bine!' }) {
  const [visible, setVisible] = useState(true);

  useEffect(() => {
    const timer = window.setTimeout(() => setVisible(false), 2200);
    return () => window.clearTimeout(timer);
  }, []);

  if (!visible) return null;

  return (
    <div className="success-celebration" aria-hidden="true">
      <div className="success-burst">
        <span className="success-star">★</span>
        <strong>{message}</strong>
      </div>
      {PARTICLES.map((particle, index) => (
        <span
          key={index}
          className="success-confetti"
          style={{
            '--confetti-x': particle.x,
            '--confetti-y': particle.y,
            '--confetti-r': particle.r,
            '--confetti-delay': particle.delay,
            '--confetti-color': particle.color,
          }}
        />
      ))}
    </div>
  );
}
