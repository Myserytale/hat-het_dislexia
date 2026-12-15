import React, { useEffect, useState } from 'react';
import { useAccessibility } from '../context/AccessibilityContext';
import { SyllableWord } from './SyllableText';

export default function KaraokeText({
  text,
  highlightKey = text,
  wordOffset = 0,
  as: Component = 'span',
  className = '',
  style
}) {
  const [activeWordIndex, setActiveWordIndex] = useState(-1);
  const syllables = useAccessibility()?.preferences?.syllable_highlight;

  useEffect(() => {
    const handleWord = (event) => {
      if (event.detail?.highlightKey !== highlightKey) {
        setActiveWordIndex(-1);
        return;
      }

      const globalWordIndex = event.detail.wordIndex;
      const localWordIndex = globalWordIndex - wordOffset;
      const wordCount = String(text)
        .split(/\s+/)
        .filter((word) => /[\p{L}\p{N}]/u.test(word))
        .length;

      setActiveWordIndex(
        localWordIndex >= 0 && localWordIndex < wordCount
          ? localWordIndex
          : -1
      );
    };

    const handleClear = (event) => {
      if (!event.detail?.highlightKey || event.detail.highlightKey === highlightKey) {
        setActiveWordIndex(-1);
      }
    };

    window.addEventListener('tts-word', handleWord);
    window.addEventListener('tts-clear', handleClear);
    return () => {
      window.removeEventListener('tts-word', handleWord);
      window.removeEventListener('tts-clear', handleClear);
    };
  }, [highlightKey, wordOffset, text]);

  useEffect(() => {
    setActiveWordIndex(-1);
  }, [text]);

  if (!text) return null;

  let wordIndex = 0;
  const parts = String(text).split(/(\s+)/);

  return (
    <Component className={className} style={style}>
      {parts.map((part, partIndex) => {
        if (!part) return null;

        if (/^\s+$/.test(part)) {
          return <React.Fragment key={`space-${partIndex}`}>{part}</React.Fragment>;
        }

        const stripped = part.replace(/[^\p{L}\p{N}-]/gu, '');
        if (!stripped) {
          return <React.Fragment key={`punct-${partIndex}`}>{part}</React.Fragment>;
        }

        const currentWordIndex = wordIndex++;
        return (
          <span
            key={`word-${partIndex}`}
            className={activeWordIndex === currentWordIndex ? 'karaoke-word active' : 'karaoke-word'}
          >
            {syllables ? <SyllableWord word={part} /> : part}
          </span>
        );
      })}
    </Component>
  );
}
