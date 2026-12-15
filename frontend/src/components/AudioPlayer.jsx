import React, { useState, useEffect } from 'react';
import { useAccessibility } from '../context/AccessibilityContext';
import { buildSpeechText } from '../utils/textFormatters';

const hasSpeech = () => typeof window !== 'undefined' && 'speechSynthesis' in window;

// Chromium/Edge load voices asynchronously: getVoices() is [] until `voiceschanged` fires.
// Resolves with the voice list as soon as it is available (or after a short timeout).
export function loadVoices(timeoutMs = 1500) {
  if (!hasSpeech()) return Promise.resolve([]);
  const voices = window.speechSynthesis.getVoices();
  if (voices.length) return Promise.resolve(voices);
  return new Promise((resolve) => {
    const done = () => {
      window.speechSynthesis.removeEventListener?.('voiceschanged', done);
      clearTimeout(timer);
      resolve(window.speechSynthesis.getVoices());
    };
    const timer = setTimeout(done, timeoutMs);
    window.speechSynthesis.addEventListener?.('voiceschanged', done);
  });
}

export function pickRomanianVoice(voices) {
  const roVoices = voices.filter((v) => v.lang && v.lang.toLowerCase().startsWith('ro'));
  return roVoices.find((v) => /andrei|elena|ioana|microsoft|natural|google/i.test(v.name))
    || roVoices.find((v) => v.localService)
    || roVoices[0]
    || null;
}

export default function AudioPlayer({ text, label = "Ascultă textul", highlightKey }) {
  const { preferences } = useAccessibility();
  const [isPlaying, setIsPlaying] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [notice, setNotice] = useState(null);

  const clearHighlight = (key = highlightKey || buildSpeechText(text)) => {
    window.dispatchEvent(new CustomEvent('tts-clear', { detail: { highlightKey: key } }));
  };

  useEffect(() => {
    // Stop speech (and clear the karaoke highlight of this text) when unmounting or when the text changes
    const key = highlightKey || buildSpeechText(text);
    return () => {
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
      window.dispatchEvent(new CustomEvent('tts-clear', { detail: { highlightKey: key } }));
    };
  }, [text, highlightKey]);

  const speak = async () => {
    if (!hasSpeech()) {
      setNotice('Acest browser nu poate citi cu voce tare. Încearcă Chrome, Edge sau Safari.');
      return;
    }

    if (isPaused) {
      window.speechSynthesis.resume();
      setIsPaused(false);
      setIsPlaying(true);
      return;
    }

    window.speechSynthesis.cancel();

    const cleanedText = buildSpeechText(text);
    if (!cleanedText) return;

    const utterance = new SpeechSynthesisUtterance(cleanedText);
    utterance.lang = 'ro-RO';
    utterance.rate = preferences.tts_speed || 0.9;
    utterance.pitch = 1.05;

    // Prefer a Romanian voice, favoring modern system voices when several are available.
    const roVoice = pickRomanianVoice(await loadVoices());
    if (roVoice) {
      utterance.voice = roVoice;
      setNotice(null);
    } else {
      setNotice('Nu am găsit o voce în limba română pe acest dispozitiv; textul va fi citit cu vocea implicită. '
        + 'Poți instala vocea română din setările de limbă ale sistemului.');
    }

    const key = highlightKey || cleanedText;
    utterance.onboundary = (event) => {
      if (typeof event.charIndex !== 'number') return;

      const beforeWord = cleanedText.slice(0, event.charIndex);
      const wordIndex = beforeWord.trim()
        ? beforeWord.trim().split(/\s+/).length
        : 0;

      window.dispatchEvent(new CustomEvent('tts-word', {
        detail: { highlightKey: key, wordIndex }
      }));
    };

    utterance.onend = () => {
      clearHighlight(key);
      setIsPlaying(false);
      setIsPaused(false);
    };

    utterance.onerror = () => {
      clearHighlight(key);
      setIsPlaying(false);
      setIsPaused(false);
    };

    window.speechSynthesis.speak(utterance);
    setIsPlaying(true);
    setIsPaused(false);
  };

  const pause = () => {
    if ('speechSynthesis' in window && isPlaying) {
      window.speechSynthesis.pause();
      setIsPaused(true);
      setIsPlaying(false);
    }
  };

  const stop = () => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      clearHighlight();
      setIsPlaying(false);
      setIsPaused(false);
    }
  };

  return (
    <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', margin: '8px 0', flexWrap: 'wrap' }}>
      {!isPlaying && !isPaused ? (
        <button className="btn btn-soft" onClick={speak} title="Citește cu voce tare textul">
          🔊 {label}
        </button>
      ) : isPlaying ? (
        <>
          <button className="btn btn-soft" onClick={pause} title="Pune pauză">
            ⏸️ Pauză
          </button>
          <button className="btn btn-secondary" onClick={stop} title="Oprește redarea">
            ⏹️ Stop
          </button>
        </>
      ) : (
        <>
          <button className="btn btn-soft" onClick={speak} title="Continuă citirea">
            ▶️ Continuă
          </button>
          <button className="btn btn-secondary" onClick={stop} title="Oprește redarea">
            ⏹️ Stop
          </button>
        </>
      )}
      {notice && (
        <span role="status" style={{ fontSize: '0.8rem', color: 'var(--text-muted)', maxWidth: '360px' }}>
          ℹ️ {notice}
        </span>
      )}
    </div>
  );
}
