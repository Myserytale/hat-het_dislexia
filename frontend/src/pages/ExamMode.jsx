import React, { useState, useEffect, useRef, useCallback } from 'react';
import AudioPlayer from '../components/AudioPlayer';
import KaraokeText from '../components/KaraokeText';
import { expandNounCases } from '../utils/textFormatters';
import { apiFetch, apiJson } from '../utils/api';
import { useAccessibility } from '../context/AccessibilityContext';

const MIN_ESSAY_WORDS = 150;
const REMINDERS_MINUTES = [30, 10];
const draftKey = (examId) => `hh_exam_draft_${examId}`;

// Same rule as the backend scorer: whitespace-separated tokens that contain a letter or digit.
export const countWords = (text) => (text || '').split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).length;

export const formatTimer = (seconds) => {
  const s = Math.max(0, seconds);
  return [Math.floor(s / 3600), Math.floor((s % 3600) / 60), s % 60].map((n) => String(n).padStart(2, '0')).join(':');
};

const readDraft = (examId) => {
  try {
    return JSON.parse(localStorage.getItem(draftKey(examId)) || 'null');
  } catch {
    return null;
  }
};

const fieldStyle = {
  width: '100%', padding: '12px 14px', borderRadius: '12px', border: '2px solid var(--border-color)',
  background: 'var(--bg-card)', color: 'var(--text-main)', fontFamily: 'inherit', fontSize: '1rem', minHeight: '48px',
};

export default function ExamMode({ onExamSubmitted, onRunningChange }) {
  const { preferences, updatePreference } = useAccessibility();
  const [exams, setExams] = useState(null);
  const [selectedId, setSelectedId] = useState(null);
  const [studentName, setStudentName] = useState(() => localStorage.getItem('hh_student_name') || '');
  const [exam, setExam] = useState(null); // full exam once started
  const [session, setSession] = useState(null); // { answers, currentIndex, timeLeft, totalSeconds, extraMinutes }
  const [showReadingText, setShowReadingText] = useState(false);
  const [reminder, setReminder] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const dialogRef = useRef(null);
  const deadline = useRef(null);
  const autoSubmitted = useRef(false);

  const loadExams = useCallback(() => {
    setError(null);
    apiJson('/api/exams')
      .then((list) => {
        setExams(list);
        setSelectedId((id) => id || (list.find((e) => readDraft(e.id)) || list[0])?.id || null);
      })
      .catch(() => setError('Nu am putut încărca simulările. Verifică dacă serverul rulează.'));
  }, []);

  useEffect(() => { loadExams(); }, [loadExams]);

  const running = Boolean(exam && session);
  useEffect(() => {
    onRunningChange?.(running);
    return () => onRunningChange?.(false);
  }, [running, onRunningChange]);

  // ----- start / resume -----
  const startExam = async (resume) => {
    setError(null);
    try {
      const data = await apiJson(`/api/exams/${selectedId}`);
      const draft = resume ? readDraft(selectedId) : null;
      const extraMinutes = draft?.extraMinutes ?? preferences.extra_time_minutes;
      const totalSeconds = (data.standard_duration_minutes + extraMinutes) * 60;
      const next = draft || { answers: {}, currentIndex: 0, timeLeft: totalSeconds, totalSeconds, extraMinutes };
      if (!draft) localStorage.removeItem(draftKey(selectedId));
      localStorage.setItem('hh_student_name', studentName.trim());
      deadline.current = Date.now() + next.timeLeft * 1000;
      autoSubmitted.current = false;
      setReminder(null);
      setShowReadingText(false);
      setExam(data);
      setSession(next);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch {
      setError('Nu am putut deschide simularea. Încearcă din nou.');
    }
  };

  // ----- timer: derived from a deadline so a throttled background tab does not drift -----
  useEffect(() => {
    if (!running) return undefined;
    const interval = setInterval(() => {
      const left = Math.max(0, Math.ceil((deadline.current - Date.now()) / 1000));
      setSession((s) => (s && s.timeLeft !== left ? { ...s, timeLeft: left } : s));
    }, 1000);
    return () => clearInterval(interval);
  }, [running]);

  // ----- auto-save -----
  useEffect(() => {
    if (running) localStorage.setItem(draftKey(exam.id), JSON.stringify(session));
  }, [running, exam, session]);

  // ----- gentle reminders -----
  const timeLeft = session?.timeLeft;
  useEffect(() => {
    const minutes = REMINDERS_MINUTES.find((m) => timeLeft === m * 60);
    if (minutes) {
      setReminder(`Mai ai ${minutes} de minute. Respiră adânc și recitește ce ai scris — ai timp.`);
    }
  }, [timeLeft]);

  const submitExam = useCallback(async (auto = false) => {
    if (!exam || !session) return;
    dialogRef.current?.open && dialogRef.current.close();
    setIsSubmitting(true);
    setError(null);
    try {
      const result = await apiJson('/api/exams/submit', {
        method: 'POST',
        body: JSON.stringify({
          exam_id: exam.id,
          student_name: studentName.trim() || 'Elev',
          answers: session.answers,
          duration_seconds: session.totalSeconds - session.timeLeft,
          accommodations_used: {
            extra_time_minutes: session.extraMinutes,
            font_family: preferences.font_family,
            font_size: preferences.font_size,
            reading_ruler: preferences.reading_ruler_enabled,
            color_theme: preferences.color_theme,
            auto_submitted: auto,
          },
        }),
      });
      localStorage.removeItem(draftKey(exam.id));
      setExam(null);
      setSession(null);
      onExamSubmitted(result);
    } catch {
      setError('Nu am putut trimite lucrarea. Răspunsurile tale sunt salvate pe acest dispozitiv — apasă „Trimite din nou”.');
    } finally {
      setIsSubmitting(false);
    }
  }, [exam, session, studentName, preferences, onExamSubmitted]);

  // ----- auto-submit when time is up -----
  useEffect(() => {
    if (running && timeLeft === 0 && !autoSubmitted.current) {
      autoSubmitted.current = true;
      submitExam(true);
    }
  }, [running, timeLeft, submitExam]);

  // =================== LOBBY ===================
  if (!running) {
    if (error && !exams) {
      return (
        <div className="card" style={{ textAlign: 'center' }}>
          <p role="alert" style={{ marginBottom: '16px', fontWeight: 600 }}>{error}</p>
          <button className="btn btn-primary" onClick={loadExams}>🔄 Reîncearcă</button>
        </div>
      );
    }
    if (!exams) return <div className="card" role="status" style={{ textAlign: 'center' }}>Se încarcă simulările... ⏳</div>;
    if (!exams.length) return <div className="card">Nu există încă simulări disponibile.</div>;

    const selected = exams.find((e) => e.id === selectedId) || exams[0];
    const draft = readDraft(selected.id);
    const extra = preferences.extra_time_minutes;

    return (
      <div>
        <div className="card" style={{ borderTop: '6px solid var(--primary-accent)' }}>
          <h2 style={{ fontSize: '1.5rem', fontWeight: 800, marginBottom: '6px' }}>🎓 Simulare Evaluarea Națională</h2>
          <p style={{ color: 'var(--text-muted)', margin: 0 }}>
            Ca la examen: răspunzi la toate cerințele, apoi trimiți lucrarea și primești nota și explicațiile.
            Poți folosi oricând audio, rigla de citire și setările de font și culoare. Asistentul Lumi nu este disponibil în timpul simulării.
          </p>
        </div>

        <fieldset className="card" style={{ border: '1px solid var(--border-color)' }}>
          <legend style={{ fontWeight: 800, padding: '0 6px' }}>1. Alege simularea</legend>
          <div style={{ display: 'grid', gap: '10px' }}>
            {exams.map((e) => (
              <label key={e.id} className={`option-label ${e.id === selected.id ? 'selected' : ''}`}>
                <input type="radio" name="exam-select" checked={e.id === selected.id} onChange={() => setSelectedId(e.id)} />
                <span>
                  <strong style={{ display: 'block' }}>{e.title}</strong>
                  <span style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>{e.description}</span>
                  {readDraft(e.id) && <span className="badge" style={{ marginTop: '6px' }}>💾 Începută — poți continua</span>}
                </span>
              </label>
            ))}
          </div>
        </fieldset>

        <div className="card" style={{ display: 'grid', gap: '16px', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))' }}>
          <div>
            <label htmlFor="exam-student-name" style={{ fontWeight: 800, display: 'block', marginBottom: '6px' }}>2. Numele tău</label>
            <input id="exam-student-name" type="text" autoComplete="given-name" maxLength={100} style={fieldStyle}
              value={studentName} placeholder="ex: Andrei" onChange={(e) => setStudentName(e.target.value)} />
          </div>
          <div>
            <label htmlFor="exam-extra-time" style={{ fontWeight: 800, display: 'block', marginBottom: '6px' }}>3. Timp suplimentar (CES)</label>
            <select id="exam-extra-time" style={fieldStyle} value={extra} aria-describedby="exam-time-summary"
              onChange={(e) => updatePreference('extra_time_minutes', parseInt(e.target.value, 10))}>
              {[0, 15, 30, 45, 60].map((m) => (
                <option key={m} value={m}>{m === 0 ? 'Fără timp suplimentar' : `+${m} minute`}</option>
              ))}
            </select>
            <p id="exam-time-summary" style={{ fontSize: '0.88rem', marginTop: '6px' }}>
              Timp total: <strong>{selected.standard_duration_minutes + extra} minute</strong>
              {' '}({selected.standard_duration_minutes} standard{extra ? ` + ${extra} adaptare CES` : ''})
            </p>
          </div>
        </div>

        {error && <p role="alert" className="status-box status-danger">{error}</p>}

        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', justifyContent: 'center' }}>
          {draft ? (
            <>
              <button className="btn btn-exam" onClick={() => startExam(true)}>
                ▶️ Continuă simularea ({formatTimer(draft.timeLeft)} rămase)
              </button>
              <button className="btn btn-secondary" onClick={() => startExam(false)}>🔄 Reîncepe de la zero</button>
            </>
          ) : (
            <button className="btn btn-exam" onClick={() => startExam(false)}>
              ▶️ Încep simularea când sunt pregătit
            </button>
          )}
        </div>
      </div>
    );
  }

  // =================== RUNNING ===================
  const { answers, currentIndex } = session;
  const questions = exam.questions;
  const q = questions[currentIndex];
  const answer = answers[q.id] || '';
  const isAnswered = (question) => Boolean((answers[question.id] || '').trim());
  const unanswered = questions.filter((question) => !isAnswered(question));
  const essayWords = q.type === 'essay' ? countWords(answer) : 0;
  const lowTime = timeLeft <= 10 * 60;

  const setAnswer = (value) => setSession((s) => ({ ...s, answers: { ...s.answers, [q.id]: value } }));
  const goTo = (index) => {
    setSession((s) => ({ ...s, currentIndex: index }));
    document.getElementById('exam-question')?.focus();
  };

  const readingOffsets = [];
  (exam.reading_text?.paragraphs || []).reduce((offset, p) => {
    readingOffsets.push(offset);
    return offset + countWords(p);
  }, 0);

  return (
    <div>
      <div className="card exam-header" style={{ borderLeft: '6px solid var(--primary-accent)', padding: '16px 20px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
          <div style={{ flex: '1 1 320px' }}>
            <h2 style={{ fontSize: '1.15rem', fontWeight: 800, marginBottom: '4px' }}>{exam.title}</h2>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', margin: 0 }}>
              {session.extraMinutes ? `Timp adaptat CES (+${session.extraMinutes} min)` : 'Timp standard'} • Răspunsurile se salvează automat pe acest dispozitiv
            </p>
          </div>
          <div className={`exam-timer ${lowTime ? 'status-warning' : ''}`} role="timer" aria-label={`Timp rămas ${formatTimer(timeLeft)}`}>
            <span style={{ fontSize: '0.75rem', fontWeight: 700, display: 'block' }}>TIMP RĂMAS</span>
            <strong style={{ fontSize: '1.35rem', fontFamily: 'monospace' }} aria-hidden="true">⏱️ {formatTimer(timeLeft)}</strong>
          </div>
        </div>

        <nav aria-label="Navigare între întrebări" className="question-nav">
          {questions.map((question, i) => (
            <button
              key={question.id}
              type="button"
              className={`question-nav-btn ${isAnswered(question) ? 'answered' : ''}`}
              aria-current={i === currentIndex ? 'step' : undefined}
              aria-label={`Întrebarea ${i + 1}${isAnswered(question) ? ', ai răspuns' : ', fără răspuns'}`}
              onClick={() => goTo(i)}
            >
              {i + 1}{isAnswered(question) && <span aria-hidden="true">✓</span>}
            </button>
          ))}
        </nav>
        <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', margin: '6px 0 0' }}>
          Ai răspuns la {questions.length - unanswered.length} din {questions.length} cerințe.
        </p>
      </div>

      {reminder && (
        <div role="status" className="status-box status-warning" style={{ display: 'flex', justifyContent: 'space-between', gap: '10px', alignItems: 'center' }}>
          <span>🌿 {reminder}</span>
          <button className="btn btn-secondary" onClick={() => setReminder(null)}>Am înțeles</button>
        </div>
      )}

      {exam.reading_text && (
        <div className="card" style={{ backgroundColor: 'var(--bg-primary)', padding: '16px 20px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px' }}>
            <div>
              <strong style={{ display: 'block' }}>
                📖 {exam.reading_text.title} {exam.reading_text.source ? `— ${exam.reading_text.source}` : ''}
              </strong>
              <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>{exam.reading_text.author}</span>
            </div>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', alignItems: 'center' }}>
              <AudioPlayer text={exam.reading_text.audio_text} highlightKey={exam.reading_text.paragraphs.join('\n\n')} label="Ascultă textul" />
              <button type="button" className="btn btn-secondary" aria-expanded={showReadingText} aria-controls="exam-reading-text"
                onClick={() => setShowReadingText((v) => !v)}>
                {showReadingText ? '🙈 Ascunde textul' : '📖 Citește textul'}
              </button>
            </div>
          </div>
          {showReadingText && (
            <div id="exam-reading-text" style={{ paddingTop: '14px', marginTop: '14px', borderTop: '1px solid var(--border-color)' }}>
              {exam.reading_text.paragraphs.map((p, i) => (
                <p key={i} style={{ marginBottom: '14px', textIndent: '20px' }}>
                  <KaraokeText text={p} highlightKey={exam.reading_text.paragraphs.join('\n\n')} wordOffset={readingOffsets[i]} />
                </p>
              ))}
            </div>
          )}
        </div>
      )}

      <section key={q.id} className="card chunk-card" aria-labelledby="exam-question">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px', flexWrap: 'wrap', gap: '8px' }}>
          <span className="badge">{q.section} • {q.points} p</span>
          <AudioPlayer text={q.audio_prompt || q.prompt} highlightKey={q.prompt} label="Ascultă cerința" />
        </div>

        <h3 id="exam-question" tabIndex={-1} style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '18px' }}>
          <KaraokeText text={expandNounCases(q.prompt)} highlightKey={q.prompt} />
        </h3>

        {q.type === 'multiple_choice' && q.options && (
          <div role="radiogroup" aria-labelledby="exam-question">
            {q.options.map((opt) => (
              <label key={opt} className={`option-label ${answer === opt ? 'selected' : ''}`}>
                <input type="radio" name={q.id} checked={answer === opt} onChange={() => setAnswer(opt)} />
                <span>{expandNounCases(opt)}</span>
              </label>
            ))}
          </div>
        )}

        {q.type === 'short_answer' && (
          <div>
            <label htmlFor={`answer-${q.id}`} style={{ fontWeight: 600, display: 'block', marginBottom: '6px' }}>Răspunsul tău</label>
            <input id={`answer-${q.id}`} type="text" maxLength={500} autoComplete="off" spellCheck={false} style={fieldStyle}
              value={answer} onChange={(e) => setAnswer(e.target.value)} />
          </div>
        )}

        {q.type === 'essay' && (
          <div>
            <label htmlFor={`answer-${q.id}`} className="sr-only">Compunerea ta</label>
            <textarea
              id={`answer-${q.id}`}
              rows={12}
              maxLength={20000}
              placeholder="Scrie aici (Introducere, Cuprins, Încheiere — fiecare într-un alineat nou)..."
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
              aria-describedby={`words-${q.id}`}
              style={{ ...fieldStyle, lineHeight: 1.8, resize: 'vertical' }}
            />
            <p id={`words-${q.id}`} aria-live="polite" style={{ marginTop: '8px', fontSize: '0.88rem', fontWeight: 700,
              color: essayWords >= MIN_ESSAY_WORDS ? 'var(--success-text)' : 'var(--text-muted)' }}>
              {essayWords} {essayWords === 1 ? 'cuvânt' : 'cuvinte'} / minimum {MIN_ESSAY_WORDS}
              {essayWords >= MIN_ESSAY_WORDS ? ' ✓' : ` — încă ${MIN_ESSAY_WORDS - essayWords}`}
            </p>
          </div>
        )}

        <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '24px', paddingTop: '16px',
          borderTop: '1px solid var(--border-color)', gap: '10px', flexWrap: 'wrap' }}>
          <button type="button" className="btn btn-secondary" disabled={currentIndex === 0} onClick={() => goTo(currentIndex - 1)}>
            ⬅️ Anterioara
          </button>
          {currentIndex < questions.length - 1 ? (
            <button type="button" className="btn btn-primary" onClick={() => goTo(currentIndex + 1)}>Următoarea ➔</button>
          ) : (
            <button type="button" className="btn btn-exam" onClick={() => dialogRef.current?.showModal()}>📨 Termin și trimit lucrarea</button>
          )}
        </div>
      </section>

      {error && (
        <div role="alert" className="status-box status-danger">
          <p style={{ marginBottom: '10px' }}>{error}</p>
          <button className="btn btn-primary" disabled={isSubmitting} onClick={() => submitExam(timeLeft === 0)}>🔄 Trimite din nou</button>
        </div>
      )}

      <div style={{ textAlign: 'center' }}>
        <button type="button" className="btn btn-soft" onClick={() => dialogRef.current?.showModal()} disabled={isSubmitting}>
          📨 Trimite lucrarea
        </button>
      </div>

      {/* Native <dialog>: focus trap, Esc to close and inert background come from the browser */}
      <dialog ref={dialogRef} className="app-dialog" aria-labelledby="submit-dialog-title" aria-describedby="submit-dialog-desc">
        <h2 id="submit-dialog-title" style={{ fontSize: '1.25rem', marginBottom: '10px' }}>Trimiți lucrarea?</h2>
        <div id="submit-dialog-desc">
          {unanswered.length ? (
            <p>
              Mai ai <strong>{unanswered.length}</strong> {unanswered.length === 1 ? 'cerință' : 'cerințe'} fără răspuns
              (întrebările {unanswered.map((u) => questions.indexOf(u) + 1).join(', ')}). Poți reveni la ele sau poți trimite acum.
            </p>
          ) : (
            <p>Ai răspuns la toate cerințele. După trimitere nu mai poți modifica răspunsurile.</p>
          )}
        </div>
        <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end', marginTop: '18px', flexWrap: 'wrap' }}>
          <button type="button" className="btn btn-secondary" autoFocus onClick={() => dialogRef.current.close()}>
            Mă mai uit o dată
          </button>
          <button type="button" className="btn btn-exam" disabled={isSubmitting} onClick={() => submitExam(false)}>
            {isSubmitting ? 'Se trimite... ⏳' : 'Da, trimit lucrarea'}
          </button>
        </div>
      </dialog>
    </div>
  );
}
