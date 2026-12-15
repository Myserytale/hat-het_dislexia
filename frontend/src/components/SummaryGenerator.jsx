import React, { useState } from 'react';
import AudioPlayer from './AudioPlayer';
import KaraokeText from './KaraokeText';

const summaryCache = new Map();

export default function SummaryGenerator({ lessonId }) {

  const [result, setResult] = useState(
    () => summaryCache.get(lessonId) ?? null
  );

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const [showSummary, setShowSummary] = useState(
    () => summaryCache.has(lessonId)
  );

  const handleGenerate = async () => {

    if (result) {
      setShowSummary(true);
      return;
    }

    setLoading(true);
    setError(null);

    try {

      const response = await fetch('/api/ai/summarize', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          lesson_id: lessonId
        })
      });

      if (!response.ok) {
        throw new Error('Request failed');
      }

      const data = await response.json();

      if (!data.success) {
        throw new Error('Summary generation failed');
      }

      summaryCache.set(lessonId, data);

      setResult(data);
      setShowSummary(true);

    } catch {

      setError(
        'Rezumatul nu a putut fi generat. Încearcă din nou.'
      );

    } finally {

      setLoading(false);

    }
  };

  return (
    <section
      className="card"
      aria-label="Rezumatul lecției"
    >

      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        flexWrap: 'wrap',
        gap: '12px'
      }}>

        <h3 style={{
          fontSize: '1.25rem',
          fontWeight: 700
        }}>
          Rezumatul lecției
        </h3>

        <button
          type="button"
          className="btn btn-secondary"
          disabled={loading}
          aria-expanded={showSummary}
          onClick={() => {
            if (showSummary) {
              setShowSummary(false);
            } else {
              handleGenerate();
            }
          }}
        >
          {loading
            ? 'Se generează...'
            : showSummary
              ? 'Ascunde rezumatul'
              : result
                ? 'Afișează rezumatul'
                : 'Generează rezumatul'}
        </button>

      </div>

      <div role="status" aria-live="polite">
        {loading && (
          <p>Se pregătește rezumatul lecției.</p>
        )}
      </div>

      {error && (
        <p role="alert">
          {error}
        </p>
      )}

      {showSummary && result && (

        <div style={{
          marginTop: '20px',
          lineHeight: 1.9
        }}>

          {/* AI label */}

          <p style={{
            color: 'var(--text-muted)',
            fontSize: '0.85rem'
          }}>
            Rezumat generat cu AI
          </p>

          {/* Short summary */}

          <h4 style={{ marginTop: '16px' }}>
            Pe scurt
          </h4>

          <div style={{ whiteSpace: 'pre-line' }}>

            <KaraokeText
              text={result.summary}
              highlightKey={result.summary}
              as="div"
            />

          </div>

          <div style={{ marginTop: '12px' }}>

            <AudioPlayer
              text={result.summary}
              highlightKey={result.summary}
              label="Ascultă rezumatul"
            />

          </div>

          {/* Main ideas */}

          <h4 style={{ marginTop: '24px' }}>
            Idei principale
          </h4>

          <ul style={{
            paddingLeft: '24px',
            marginTop: '10px'
          }}>

            {result.main_ideas.map((idea, index) => (

              <li
                key={index}
                style={{ marginBottom: '12px' }}
              >
                {idea}
              </li>

            ))}

          </ul>

          {/* Keywords */}

          <h4 style={{ marginTop: '24px' }}>
            Cuvinte-cheie
          </h4>

          <div style={{
            display: 'flex',
            flexWrap: 'wrap',
            gap: '8px',
            marginTop: '10px'
          }}>

            {result.key_words.map((word, index) => (

              <span
                key={index}
                className="keyword-tag"
              >
                {word}
              </span>

            ))}

          </div>

          {/* Memory tip */}

          <div style={{
            backgroundColor: 'var(--primary-accent-light)',
            padding: '18px',
            borderRadius: '12px',
            marginTop: '24px'
          }}>

            <h4>
              De reținut
            </h4>

            <p style={{ marginTop: '8px' }}>
              {result.memory_tip}
            </p>

          </div>

        </div>

      )}

    </section>
  );
}