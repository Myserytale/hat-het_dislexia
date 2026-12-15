import React, { useState, useEffect } from 'react';
import AudioPlayer from '../components/AudioPlayer';
import { expandNounCases } from '../utils/textFormatters';
import { apiJson } from '../utils/api';
import { formatTimer } from './ExamMode';

const formatDate = (iso) => (iso ? new Date(iso).toLocaleString('ro-RO', { dateStyle: 'medium', timeStyle: 'short' }) : '');
const formatScore = (n) => (n == null ? '—' : Number(n).toLocaleString('ro-RO', { maximumFractionDigits: 1 }));

function EssayCoach({ resultId }) {
  const [state, setState] = useState({ status: 'idle', data: null });
  useEffect(() => setState({ status: 'idle', data: null }), [resultId]);

  const load = () => {
    setState({ status: 'loading', data: null });
    apiJson('/api/ai/essay-feedback', { method: 'POST', body: JSON.stringify({ result_id: resultId }) })
      .then((data) => setState({ status: 'done', data }))
      .catch(() => setState({ status: 'error', data: null }));
  };

  const { status, data } = state;
  const sections = data && [['💪 Ce ai făcut bine', data.strengths], ['🔧 Ce poți îmbunătăți', data.improvements], ['🪜 Pașii următori', data.next_steps]];

  return (
    <div className="card no-print-break">
      <h3 style={{ fontSize: '1.15rem', fontWeight: 800, marginBottom: '6px' }}>✍️ Sfaturi pentru compunere</h3>
      {status === 'idle' && (
        <button className="btn btn-soft no-print" onClick={load}>Primește sfaturi pentru compunerea ta</button>
      )}
      {status === 'loading' && <p role="status">Se citește compunerea... ⏳</p>}
      {status === 'error' && (
        <p role="alert">Nu am putut pregăti sfaturile acum. <button className="btn btn-secondary" onClick={load}>Reîncearcă</button></p>
      )}
      {data && (
        <div>
          <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
            {data.word_count} cuvinte • {data.paragraphs} {data.paragraphs === 1 ? 'alineat' : 'alineate'}
          </p>
          <AudioPlayer label="Ascultă sfaturile" text={sections.map(([t, items]) => `${t.slice(2)}: ${items.join('. ')}`).join('. ')} />
          {sections.map(([title, items]) => items.length > 0 && (
            <div key={title} style={{ marginTop: '10px' }}>
              <strong>{title}</strong>
              <ul style={{ paddingLeft: '20px' }}>{items.map((item, i) => <li key={i}>{item}</li>)}</ul>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function History({ history, currentId, onOpen }) {
  if (!history) return null;
  const { attempts, stats } = history;
  if (!attempts.length) return null;
  return (
    <section className="card no-print" aria-labelledby="history-title">
      <h3 id="history-title" style={{ fontSize: '1.15rem', fontWeight: 800, marginBottom: '10px' }}>📈 Simulările tale</h3>
      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '12px' }}>
        <span className="badge">{stats.attempts} {stats.attempts === 1 ? 'încercare' : 'încercări'}</span>
        <span className="badge">Cel mai bun: {formatScore(stats.best_score)}</span>
        <span className="badge">Media: {formatScore(stats.average_score)}</span>
        {stats.attempts > 1 && (
          <span className={`badge ${stats.improvement >= 0 ? 'status-success' : ''}`}>
            Evoluție: {stats.improvement > 0 ? '+' : ''}{formatScore(stats.improvement)} puncte
          </span>
        )}
      </div>
      <div style={{ overflowX: 'auto' }}>
        <table className="history-table">
          <caption className="sr-only">Istoricul simulărilor, cele mai recente primele</caption>
          <thead>
            <tr><th scope="col">Data</th><th scope="col">Simularea</th><th scope="col">Punctaj</th><th scope="col">Durată</th><th scope="col"><span className="sr-only">Acțiune</span></th></tr>
          </thead>
          <tbody>
            {attempts.map((a) => (
              <tr key={a.result_id} aria-current={a.result_id === currentId ? 'true' : undefined}>
                <td>{formatDate(a.created_at)}</td>
                <td>{a.exam_id.replace('simulare-en-romana-', '').replace('-', ' ')}</td>
                <td><strong>{formatScore(a.total_score)}</strong> / {formatScore(a.max_score)}</td>
                <td>{a.duration_seconds != null ? formatTimer(a.duration_seconds) : '—'}</td>
                <td>
                  {a.result_id === currentId ? <span className="badge">Deschis</span> : (
                    <button className="btn btn-secondary" onClick={() => onOpen(a.result_id)}
                      aria-label={`Deschide raportul din ${formatDate(a.created_at)}`}>
                      Deschide
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export default function ResultsPage({ result: initialResult, onGoToLesson, onRestartExam }) {
  const [result, setResult] = useState(initialResult);
  const [history, setHistory] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => setResult(initialResult), [initialResult]);
  useEffect(() => {
    apiJson('/api/exams/results?limit=20').then(setHistory).catch(() => setHistory({ attempts: [], stats: {} }));
  }, [initialResult]);

  const openResult = (id) => {
    setError(null);
    apiJson(`/api/exams/results/${id}`)
      .then((data) => {
        setResult(data);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      })
      .catch(() => setError('Nu am putut deschide raportul.'));
  };

  if (!result) {
    return (
      <div>
        <div className="card" style={{ textAlign: 'center', padding: '32px' }}>
          <span style={{ fontSize: '2.4rem' }} aria-hidden="true">🗂️</span>
          <h2 style={{ fontSize: '1.4rem', fontWeight: 800, margin: '8px 0' }}>Niciun raport deschis</h2>
          <p style={{ color: 'var(--text-muted)', marginBottom: '16px' }}>
            {history?.attempts?.length
              ? 'Alege mai jos o simulare din istoric ca să-i vezi raportul.'
              : 'Încă nu ai terminat nicio simulare. Când trimiți una, raportul apare aici.'}
          </p>
          <button className="btn btn-exam" onClick={onRestartExam}>🎓 Începe o simulare</button>
        </div>
        {error && <p role="alert" className="status-box status-danger">{error}</p>}
        <History history={history} currentId={null} onOpen={openResult} />
      </div>
    );
  }

  const hasMistakes = result.mistakes?.length > 0;
  const recommendedTitles = (result.recommendations || []).map((r) => r.title).join(', ');
  const summaryAudio = [
    `Ai obținut ${formatScore(result.total_score)} puncte din ${formatScore(result.max_score)}.`,
    result.feedback_message,
    hasMistakes && recommendedTitles ? `Lecții recomandate: ${recommendedTitles}.` : '',
  ].join(' ');

  return (
    <div className="results-page">
      <div className="card" style={{ textAlign: 'center', padding: '28px 20px', borderTop: '6px solid var(--primary-accent)' }}>
        <p className="print-only" style={{ fontWeight: 700 }}>Hát-Hét Dislexia — Raport simulare Evaluarea Națională</p>
        <span style={{ fontSize: '2.6rem' }} aria-hidden="true">{result.passed ? '🌟' : '🌱'}</span>
        <h2 style={{ fontSize: '1.6rem', fontWeight: 800, margin: '8px 0' }}>
          {result.student_name ? `${result.student_name}, ai` : 'Ai'} finalizat simularea!
        </h2>
        <p className="score-display" aria-label={`Punctaj ${formatScore(result.total_score)} din ${formatScore(result.max_score)}`}>
          <strong>{formatScore(result.total_score)}</strong> / {formatScore(result.max_score)} puncte
        </p>
        <p style={{ maxWidth: '620px', margin: '0 auto 14px' }}>{expandNounCases(result.feedback_message)}</p>
        <div className="no-print"><AudioPlayer text={summaryAudio} label="Ascultă rezultatul" /></div>
        <div style={{ marginTop: '12px', display: 'flex', gap: '8px', justifyContent: 'center', flexWrap: 'wrap', fontSize: '0.85rem' }}>
          {result.created_at && <span className="badge">📅 {formatDate(result.created_at)}</span>}
          {result.duration_seconds != null && <span className="badge">⏱️ {formatTimer(result.duration_seconds)}</span>}
          {result.accommodations_used?.extra_time_minutes > 0 && (
            <span className="badge">CES: +{result.accommodations_used.extra_time_minutes} min</span>
          )}
          {result.accommodations_used?.auto_submitted && <span className="badge">Trimisă automat la final de timp</span>}
        </div>
      </div>

      {result.recommendations?.length > 0 && (
        <div className="card" style={{ borderLeft: '6px solid var(--primary-accent)' }}>
          <h3 style={{ fontSize: '1.2rem', fontWeight: 800 }}>🎯 Ce merită să mai exersezi</h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '14px', marginTop: '14px' }}>
            {result.recommendations.map((rec) => (
              <div key={rec.lesson_id} className="recommendation-card">
                <div>
                  <span className="badge" style={{ marginBottom: '8px' }}>{rec.category}</span>
                  <h4 style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '6px' }}>{rec.title}</h4>
                  <p style={{ fontSize: '0.86rem', color: 'var(--text-muted)', marginBottom: '12px' }}>{expandNounCases(rec.reason)}</p>
                </div>
                <button className="btn btn-primary no-print" style={{ width: '100%' }} onClick={() => onGoToLesson(rec.lesson_id)}>
                  📘 Deschide lecția
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {hasMistakes ? (
        <div className="card">
          <h3 style={{ fontSize: '1.2rem', fontWeight: 800, marginBottom: '6px' }}>📝 Cerințe de revăzut</h3>
          <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginBottom: '16px' }}>
            Fiecare greșeală vine cu explicația din barem. Le poți asculta pe rând.
          </p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            {result.mistakes.map((m) => (
              <article key={m.question_id} className="mistake-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px', flexWrap: 'wrap', gap: '6px' }}>
                  <span className="badge">{m.section} • {m.topic}</span>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span className="badge-zero">−{formatScore(m.points_lost)} p</span>
                    <span className="no-print">
                      <AudioPlayer label="Ascultă"
                        text={`${m.prompt}. Varianta potrivită: ${m.correct_answer}. Explicație: ${m.rubric_explanation}. ${m.encouraging_tip}`} />
                    </span>
                  </div>
                </div>
                <p style={{ fontWeight: 600, marginBottom: '10px' }}>{expandNounCases(m.prompt)}</p>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '10px', fontSize: '0.9rem', marginBottom: '10px' }}>
                  <div className="status-box status-neutral"><strong>Răspunsul tău:</strong> {m.user_answer ? expandNounCases(m.user_answer) : <em>fără răspuns</em>}</div>
                  <div className="status-box status-info"><strong>Varianta potrivită:</strong> {expandNounCases(m.correct_answer)}</div>
                </div>
                <p style={{ fontSize: '0.9rem' }}><strong>Explicație:</strong> {expandNounCases(m.rubric_explanation)}</p>
                <p style={{ fontSize: '0.86rem', color: 'var(--text-muted)', fontStyle: 'italic', marginTop: '6px' }}>💡 {expandNounCases(m.encouraging_tip)}</p>
              </article>
            ))}
          </div>
        </div>
      ) : (
        <div className="card status-success" style={{ textAlign: 'center' }}>
          <h3 style={{ fontSize: '1.2rem', fontWeight: 800 }}>🌟 Ai răspuns corect la toate cerințele!</h3>
        </div>
      )}

      <EssayCoach resultId={result.result_id} />

      {error && <p role="alert" className="status-box status-danger">{error}</p>}
      <History history={history} currentId={result.result_id} onOpen={openResult} />

      <div className="no-print" style={{ display: 'flex', justifyContent: 'center', gap: '12px', marginTop: '24px', flexWrap: 'wrap' }}>
        <button className="btn btn-secondary" onClick={() => window.print()}>🖨️ Printează / salvează PDF</button>
        <button className="btn btn-exam" onClick={onRestartExam}>🔄 O nouă simulare</button>
      </div>
    </div>
  );
}
