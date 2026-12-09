import React from 'react';
import AudioPlayer from '../components/AudioPlayer';
import { expandNounCases } from '../utils/textFormatters';

export default function ResultsPage({ result, onGoToLesson, onRestartExam }) {
  if (!result) return null;

  const hasMistakes = result.mistakes && result.mistakes.length > 0;
  const recommendedTitles = (result.recommendations || []).map((r) => r.title).join(', ');
  const summaryAudio = hasMistakes
    ? `Ai finalizat simularea! Iată ce lecții merită să mai repeți în ritmul tău: ${recommendedTitles}.`
    : 'Felicitări! Ai parcurs toate cerințele simulării fără greșeli. Poți continua să răsfoiești lecțiile oricând dorești.';

  return (
    <div>
      {/* Encouraging Header Focused on Next Learning Steps (de-emphasizing score) */}
      <div className="card" style={{ textAlign: 'center', padding: '28px 20px', borderTop: '6px solid var(--primary-accent)' }}>
        <span style={{ fontSize: '2.8rem' }} aria-hidden="true">
          {hasMistakes ? '🌱' : '🌟'}
        </span>
        <h2 style={{ fontSize: '1.7rem', fontWeight: 800, marginTop: '8px', marginBottom: '8px' }}>
          {hasMistakes
            ? 'Ai finalizat simularea! Uite ce merită să mai exersezi'
            : 'Ai finalizat simularea! Parcurs excelent'}
        </h2>

        <p style={{ fontSize: '1.02rem', color: 'var(--text-main)', maxWidth: '620px', margin: '0 auto 14px auto', lineHeight: 1.7 }}>
          {hasMistakes
            ? 'Cel mai important este să știi exact unde să revii, fără stres. Am pregătit mai jos lecțiile potrivite pentru tine.'
            : 'Ai răspuns cu atenție la toate cerințele! Fiecare pas parcurs îți dă mai multă încredere pentru examen.'}
        </p>

        <AudioPlayer text={summaryAudio} label="Ascultă recomandările" />

        <div style={{ marginTop: '14px', display: 'flex', gap: '10px', justifyContent: 'center', flexWrap: 'wrap' }}>
          <span className="badge">✓ Simulare completă</span>
          <span
            className="badge"
            style={{
              backgroundColor: 'var(--neutral-surface)',
              color: 'var(--neutral-text)',
              border: '1px solid var(--neutral-border)'
            }}
          >
            {hasMistakes
              ? `${result.recommendations?.length || 1} ${(result.recommendations?.length || 1) === 1 ? 'capitol recomandat' : 'capitole recomandate'} de reluat`
              : 'Toate capitolele parcurse cu succes'}
          </span>
        </div>
      </div>

      {/* HERO SECTION: Recommended Lessons (Ce ar trebui să mai înveți) */}
      {result.recommendations && result.recommendations.length > 0 && (
        <div className="card" style={{ borderLeft: '6px solid var(--primary-accent)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px' }}>
            <span style={{ fontSize: '1.6rem' }} aria-hidden="true">🎯</span>
            <div>
              <h3 style={{ fontSize: '1.25rem', fontWeight: 800 }}>
                {hasMistakes ? 'Ce ar trebui să mai înveți (Recomandări pentru tine)' : 'Lecții de aprofundat'}
              </h3>
              <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', margin: 0 }}>
                Apasă pe o lecție de mai jos pentru a o parcurge pe bucăți mici, în ritmul tău.
              </p>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '14px', marginTop: '14px' }}>
            {result.recommendations.map((rec, rIdx) => (
              <div
                key={rIdx}
                style={{
                  padding: '16px',
                  borderRadius: '12px',
                  backgroundColor: 'var(--bg-primary)',
                  border: '1px solid var(--border-color)',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between'
                }}
              >
                <div>
                  <span className="badge" style={{ marginBottom: '8px' }}>{rec.category}</span>
                  <h4 style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '6px' }}>{rec.title}</h4>
                  <p style={{ fontSize: '0.86rem', color: 'var(--text-muted)', marginBottom: '12px' }}>
                    {expandNounCases(rec.reason)}
                  </p>
                </div>
                <button
                  className="btn btn-primary"
                  style={{ width: '100%', padding: '10px' }}
                  onClick={() => onGoToLesson(rec.lesson_id)}
                >
                  📘 Începe această lecție ➔
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Calm Review Section (Zero negative points, zero discouraging red colors) */}
      {hasMistakes ? (
        <div className="card">
          <h3 style={{ fontSize: '1.2rem', fontWeight: 800, marginBottom: '6px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span aria-hidden="true">📝</span> Exerciții de recapitulat împreună
          </h3>
          <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginBottom: '16px' }}>
            Uite cerințele pe care le poți revedea liniștit. Punctajele necompletate sunt marcate neutru cu 0.
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            {result.mistakes.map((m, mIdx) => (
              <div
                key={mIdx}
                style={{
                  padding: '16px',
                  borderRadius: '14px',
                  border: '1px solid var(--border-color)',
                  backgroundColor: 'var(--bg-primary)'
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px', flexWrap: 'wrap', gap: '6px' }}>
                  <span className="badge">{m.section} • {m.topic}</span>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span className="badge-zero" title="0 puncte la acest exercițiu" aria-label="0 puncte">
                      0
                    </span>
                    <AudioPlayer
                      text={`${m.prompt}. Varianta potrivită: ${m.correct_answer}. Explicație: ${m.rubric_explanation}`}
                      label="Ascultă"
                    />
                  </div>
                </div>

                <p style={{ fontSize: '0.98rem', fontWeight: 600, marginBottom: '10px' }}>
                  {expandNounCases(m.prompt)}
                </p>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '10px', fontSize: '0.9rem', marginBottom: '10px' }}>
                  <div style={{
                    padding: '10px 12px',
                    borderRadius: '8px',
                    backgroundColor: 'var(--neutral-surface)',
                    color: 'var(--neutral-text)',
                    border: '1px solid var(--neutral-border)'
                  }}>
                    <strong>Răspunsul tău:</strong> {expandNounCases(m.user_answer)}
                  </div>
                  <div style={{
                    padding: '10px 12px',
                    borderRadius: '8px',
                    backgroundColor: 'var(--primary-accent-light)',
                    color: 'var(--text-main)',
                    border: '1px solid var(--border-color)'
                  }}>
                    <strong>Varianta potrivită:</strong> {expandNounCases(m.correct_answer)}
                  </div>
                </div>

                <div style={{ fontSize: '0.88rem', color: 'var(--text-main)', marginTop: '8px' }}>
                  <strong>Explicație:</strong> {expandNounCases(m.rubric_explanation)}
                </div>

                <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', fontStyle: 'italic', marginTop: '6px' }}>
                  💡 {expandNounCases(m.encouraging_tip)}
                </div>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div
          className="card"
          style={{
            textAlign: 'center',
            padding: '24px',
            backgroundColor: 'var(--correct-bg)',
            color: 'var(--correct-text)',
            border: '1px solid var(--correct-border)'
          }}
        >
          <h3 style={{ fontSize: '1.2rem', color: 'var(--correct-text)', fontWeight: 800 }}>
            🌟 Felicitări! Ai răspuns potrivit la toate exercițiile din simulare!
          </h3>
        </div>
      )}

      {/* Bottom actions */}
      <div style={{ display: 'flex', justifyContent: 'center', gap: '12px', marginTop: '24px' }}>
        <button className="btn btn-secondary" onClick={onRestartExam}>
          🔄 Încearcă o nouă simulare
        </button>
      </div>
    </div>
  );
}
