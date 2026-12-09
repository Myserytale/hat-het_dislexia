import React, { useState, useEffect } from 'react';
import { useAccessibility } from '../context/AccessibilityContext';

export default function ReadingRuler() {
  const { preferences } = useAccessibility();
  const [topPos, setTopPos] = useState(200);

  useEffect(() => {
    if (!preferences.reading_ruler_enabled) return;

    const handlePointerMove = (e) => {
      if (typeof e.clientY === 'number') {
        setTopPos(e.clientY);
      }
    };

    window.addEventListener('pointermove', handlePointerMove, { passive: true });
    window.addEventListener('mousemove', handlePointerMove, { passive: true });
    return () => {
      window.removeEventListener('pointermove', handlePointerMove);
      window.removeEventListener('mousemove', handlePointerMove);
    };
  }, [preferences.reading_ruler_enabled]);

  if (!preferences.reading_ruler_enabled) return null;

  return (
    <div 
      className="reading-ruler-overlay" 
      style={{ top: `${topPos}px` }}
      aria-hidden="true"
    />
  );
}
