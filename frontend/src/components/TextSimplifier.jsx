import React, { useState } from 'react';
import AudioPlayer from './AudioPlayer';
import KaraokeText from './KaraokeText';

const simplificationCache = new Map();

export default function TextSimplifier({ text }) {
  const [result, setResult] = useState(
  () => simplificationCache.get(text)?.result ?? null
);

const [loading, setLoading] = useState(false);
const [error, setError] = useState(null);

const [showSimplified, setShowSimplified] = useState(
  () => simplificationCache.get(text)?.showSimplified ?? false
);

  const handleSimplify = async () => {
    if (result) {
        simplificationCache.set(text, {
            result,
            showSimplified: true
        });

        setShowSimplified(true);
        return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/ai/simplify', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ text })
      });

      if (!response.ok) {
        throw new Error('Request failed');
      }

      const data = await response.json();

      if (!data.success) {
        throw new Error('Simplification failed');
      }

      setResult(data);
      setShowSimplified(true);

    } catch {
      setError(
        'Textul nu a putut fi simplificat. Încearcă din nou.'
      );

    } finally {
      setLoading(false);
    }
  };

  const displayedText = showSimplified && result
    ? result.simplified_text
    : text;

  return (
    <div>

      <div style={{
        display: 'flex',
        flexWrap: 'wrap',
        gap: '10px',
        marginBottom: '16px'
      }}>

        <button
          type="button"
          className="btn btn-secondary"
          disabled={loading}
          aria-expanded={showSimplified}
          onClick={() => {
            if (showSimplified) {

                simplificationCache.set(text, {
                result,
                showSimplified: false
                });

                setShowSimplified(false);

            } else {
                handleSimplify();
            }
         }}
        >
          {loading
            ? 'Se simplifică...'
            : showSimplified
              ? 'Afișează textul original'
              : 'Simplifică textul'}
        </button>

        {showSimplified && result && (
          <AudioPlayer
            text={result.simplified_text}
            highlightKey={result.simplified_text}
            label="Ascultă textul simplificat"
          />
        )}

      </div>

      <div role="status" aria-live="polite">
        {loading && (
          <p>Se pregătește versiunea simplificată.</p>
        )}
      </div>

      {error && (
        <p role="alert">
          {error}
        </p>
      )}

      {showSimplified && (
        <div style={{
          marginBottom: '12px',
          fontWeight: 700
        }}>
          Text simplificat cu AI
        </div>
      )}

      <div
        aria-busy={loading}
        style={{
          whiteSpace: 'pre-line',
          fontSize: '1.05rem',
          lineHeight: 1.9,
          marginBottom: '20px'
        }}
      >
        <KaraokeText
          text={displayedText}
          highlightKey={displayedText}
          as="div"
        />
      </div>

      {showSimplified && result?.key_words?.length > 0 && (
        <div style={{
          display: 'flex',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '8px',
          marginBottom: '16px'
        }}>

          <strong>Cuvinte-cheie:</strong>

          {result.key_words.map((word, index) => (
            <span
              key={index}
              className="keyword-tag"
            >
              {word}
            </span>
          ))}

        </div>
      )}

    </div>
  );
}