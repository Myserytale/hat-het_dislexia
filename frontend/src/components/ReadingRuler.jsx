import React, { useState, useEffect } from 'react';
import { useAccessibility } from '../context/AccessibilityContext';

const TINTS = {
  yellow: ['rgba(254, 240, 138, 0.25)', 'rgba(234, 179, 8, 0.7)'],
  blue: ['rgba(186, 230, 253, 0.3)', 'rgba(2, 132, 199, 0.6)'],
  green: ['rgba(187, 247, 208, 0.3)', 'rgba(22, 163, 74, 0.6)'],
  rose: ['rgba(254, 205, 211, 0.3)', 'rgba(225, 29, 72, 0.55)'],
};

// Follows the mouse/pen, a finger on touchscreens, and keyboard focus (Tab navigation).
export default function ReadingRuler() {
  const { preferences } = useAccessibility();
  const [topPos, setTopPos] = useState(200);

  useEffect(() => {
    if (!preferences.reading_ruler_enabled) return undefined;

    const onPointer = (e) => typeof e.clientY === 'number' && setTopPos(e.clientY);
    const onTouch = (e) => e.touches?.[0] && setTopPos(e.touches[0].clientY);
    const onFocus = (e) => {
      const rect = e.target?.getBoundingClientRect?.();
      if (rect && rect.height) setTopPos(rect.top + rect.height / 2);
    };

    window.addEventListener('pointermove', onPointer, { passive: true });
    window.addEventListener('touchstart', onTouch, { passive: true });
    window.addEventListener('touchmove', onTouch, { passive: true });
    document.addEventListener('focusin', onFocus);
    return () => {
      window.removeEventListener('pointermove', onPointer);
      window.removeEventListener('touchstart', onTouch);
      window.removeEventListener('touchmove', onTouch);
      document.removeEventListener('focusin', onFocus);
    };
  }, [preferences.reading_ruler_enabled]);

  if (!preferences.reading_ruler_enabled) return null;

  const [fill, border] = TINTS[preferences.ruler_tint] || TINTS.yellow;
  return (
    <div
      className="reading-ruler-overlay"
      data-testid="reading-ruler"
      style={{
        top: `${topPos}px`,
        height: `${preferences.ruler_height || 48}px`,
        backgroundColor: fill,
        borderTopColor: border,
        borderBottomColor: border,
      }}
      aria-hidden="true"
    />
  );
}
