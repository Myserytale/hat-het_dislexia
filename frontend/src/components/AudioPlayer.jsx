import React, { useState, useEffect } from 'react';
import { useAccessibility } from '../context/AccessibilityContext';
import { buildSpeechText } from '../utils/textFormatters';

export default function AudioPlayer({ text, label = "Ascultă textul", highlightKey }) {
  const { preferences } = useAccessibility();
  const [isPlaying, setIsPlaying] = useState(false);
  const [isPaused, setIsPaused] = useState(false);

  const clearHighlight = (key = highlightKey || buildSpeechText(text)) => {
    window.dispatchEvent(new CustomEvent('tts-clear', { detail: { highlightKey: key } }));
  };

  useEffect(() => {
    // Stop speech when component unmounts or text changes
    return () => {
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
      clearHighlight();
    };
  }, [text]);

  const speak = () => {
    if (!('speechSynthesis' in window)) {
      alert("Browserul tău nu suportă sinteza vocală directă.");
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
    const voices = window.speechSynthesis.getVoices();
    const roVoices = voices.filter(v => v.lang.toLowerCase().startsWith('ro'));
    const roVoice = roVoices.find(v => /andrei|elena|microsoft|natural/i.test(v.name))
      || roVoices.find(v => v.localService)
      || roVoices[0];
    if (roVoice) {
      utterance.voice = roVoice;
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
    <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', margin: '8px 0' }}>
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
    </div>
  );
}
