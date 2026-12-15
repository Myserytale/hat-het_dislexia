import React from 'react';
import { syllabify } from '../utils/syllables';

// Renders a word (or text) with alternating syllable colours; screen readers get the plain word.
export function SyllableWord({ word }) {
  const match = /^([^\p{L}]*)([\p{L}-]+)([^\p{L}]*)$/u.exec(word);
  if (!match) return word;
  const [, lead, core, tail] = match;
  const parts = core.split('-').flatMap((piece, i) => (i ? ['-', ...syllabify(piece)] : syllabify(piece)));
  let syllableIndex = 0;
  return (
    <>
      {lead}
      <span aria-label={core} role="text">
        {parts.map((part, i) =>
          part === '-' ? <span key={i} aria-hidden="true">-</span> : (
            <span key={i} aria-hidden="true" className={syllableIndex++ % 2 ? 'syllable syllable-b' : 'syllable syllable-a'}>
              {part}
            </span>
          ))}
      </span>
      {tail}
    </>
  );
}

export default function SyllableText({ text, as: Component = 'span', className, style }) {
  if (!text) return null;
  return (
    <Component className={className} style={style}>
      {String(text).split(/(\s+)/).map((part, i) => (/^\s*$/.test(part) ? part : <SyllableWord key={i} word={part} />))}
    </Component>
  );
}
