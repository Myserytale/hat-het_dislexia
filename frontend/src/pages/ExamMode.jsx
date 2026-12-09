import React, { useState, useEffect, useCallback } from 'react';
import AudioPlayer from '../components/AudioPlayer';
import KaraokeText from '../components/KaraokeText';
import SuccessCelebration from '../components/SuccessCelebration';
import { expandNounCases } from '../utils/textFormatters';

export default function ExamMode({ onExamSubmitted }) {
  const [exam, setExam] = useState(null);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [checkedFeedback, setCheckedFeedback] = useState({});
  const [showReadingText, setShowReadingText] = useState(false);
  const [timeLeftSeconds, setTimeLeftSeconds] = useState(180 * 60); // 180 mins with accommodation
  const [isChecking, setIsChecking] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [checkError, setCheckError] = useState(null);

  const loadExam = useCallback(() => {
    setLoading(true);
    setError(null);
    fetch('/api/exams/simulare-en-romana-model-1')
      .then((res) => {
        if (!res.ok) throw new Error('Eroare la încărcarea simulării.');
        return res.json();
      })
      .then((data) => {
        setExam(data);
        setCurrentIndex(0);
        setAnswers({});
        setCheckedFeedback({});
        setShowReadingText(false);
        setTimeLeftSeconds(data.accommodated_duration_minutes * 60);
        setLoading(false);
      })
      .catch(() => {
        setError('Nu am putut încărca simularea de examen. Verifică conexiunea cu serverul.');
        setLoading(false);
      });
  }, []);

  useEffect(() => {
    loadExam();
  }, [loadExam]);

  // Timer countdown
  useEffect(() => {
    if (!exam || timeLeftSeconds <= 0) return;
    const interval = setInterval(() => {
      setTimeLeftSeconds((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(interval);
  }, [exam, timeLeftSeconds]);

  const formatTimer = (seconds) => {
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    return `${hrs.toString().padStart(2, '0')}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const handleSelectOption = (questionId, option) => {
    if (checkedFeedback[questionId]) return;
    setCheckError(null);
    setAnswers((prev) => ({ ...prev, [questionId]: option }));
  };

  const handleEssayChange = (questionId, text) => {
    setCheckError(null);
    setAnswers((prev) => ({ ...prev, [questionId]: text }));
    // Allow re-checking essay if edited
    if (checkedFeedback[questionId]) {
      setCheckedFeedback((prev) => {
        const next = { ...prev };
        delete next[questionId];
        return next;
      });
    }
  };

  const handleCheckQuestion = async (question) => {
    const userAns = (answers[question.id] || '').trim();
    if (!userAns || isChecking) return;

    setIsChecking(true);
    setCheckError(null);
    try {
      const response = await fetch('/api/exams/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          exam_id: exam.id,
          student_name: 'Elev',
          answers: { [question.id]: userAns }
        })
      });

      if (!response.ok) throw new Error('Eroare la verificarea răspunsului');
      const evalResult = await response.json();
      const mistake = (evalResult.mistakes || []).find((m) => m.question_id === question.id);

      setCheckedFeedback((prev) => ({
        ...prev,
        [question.id]: mistake
          ? {
              isCorrect: false,
              correctAnswer: mistake.correct_answer,
              explanation: mistake.rubric_explanation,
              tip: mistake.encouraging_tip
            }
          : {
              isCorrect: true,
              correctAnswer: userAns,
              explanation: 'Ai ales răspunsul potrivit pentru această cerință.',
              tip: ''
            }
      }));
    } catch (err) {
      setCheckError('Nu am putut verifica răspunsul acum. Încearcă din nou.');
    } finally {
      setIsChecking(false);
    }
  };

  const handleNextQuestion = () => {
    if (exam && currentIndex < exam.questions.length - 1) {
      setCheckError(null);
      setCurrentIndex((prev) => prev + 1);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  const handlePrevQuestion = () => {
    if (currentIndex > 0) {
      setCheckError(null);
      setCurrentIndex((prev) => prev - 1);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  const handleFinishExam = async () => {
    setIsSubmitting(true);
    try {
      const response = await fetch('/api/exams/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          exam_id: exam.id,
          student_name: 'Elev',
          answers: answers
        })
      });

      if (!response.ok) throw new Error('Eroare la trimiterea simulării');
      const resultData = await response.json();
      onExamSubmitted(resultData);
    } catch (err) {
      setCheckError('A apărut o eroare la salvarea simulării. Te rugăm să reîncerci.');
      setIsSubmitting(false);
    }
  };

  if (loading) {
    return <div className="card" style={{ textAlign: 'center', padding: '40px' }}>Se pregătește simularea de examen... ⏳</div>;
  }

  if (error) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '32px' }}>
        <p style={{ marginBottom: '16px', fontWeight: 600 }}>{error}</p>
        <button className="btn btn-primary" onClick={loadExam}>
          🔄 Reîncearcă
        </button>
      </div>
    );
  }

  if (!exam || !exam.questions || exam.questions.length === 0) {
    return <div className="card">Nu a fost găsită nicio simulare de examen activă.</div>;
  }

  const totalQuestions = exam.questions.length;
  const q = exam.questions[currentIndex];
  const currentFeedback = checkedFeedback[q.id] || null;
  const currentAnswer = answers[q.id] || '';
  const hasAnswer = currentAnswer.trim().length > 0;
  const progressPercent = ((currentIndex + 1) / totalQuestions) * 100;
  const essayWordCount = q.type === 'essay' && currentAnswer.trim()
    ? currentAnswer.trim().split(/\s+/).length
    : 0;
  const readingParagraphWordOffsets = [];
  let readingWordOffset = 0;
  (exam.reading_text?.paragraphs || []).forEach((paragraph) => {
    readingParagraphWordOffsets.push(readingWordOffset);
    readingWordOffset += String(paragraph)
      .split(/\s+/)
      .filter((word) => /[\p{L}\p{N}]/u.test(word))
      .length;
  });

  return (
    <div>
      {/* Exam Accommodations Banner + Single-Question Progress */}
      <div className="card" style={{ borderLeft: '6px solid var(--primary-accent)', padding: '16px 20px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
          <div style={{ flex: '1 1 360px' }}>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '6px' }}>
              <span className="badge">
                🎓 Simulare Evaluarea Națională
              </span>
              <span className="badge">
                Întrebarea {currentIndex + 1} din {totalQuestions}
              </span>
            </div>
            <h2 style={{ fontSize: '1.2rem', fontWeight: 800, marginBottom: '4px' }}>{exam.title}</h2>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', margin: 0 }}>
              Sprijin activ: Timp adaptat (+60 min) • Citire audio pentru fiecare cerință • O singură întrebare pe ecran
            </p>
          </div>

          {/* Calm Live Timer */}
          <div style={{
            backgroundColor: 'var(--bg-primary)',
            color: 'var(--text-main)',
            padding: '10px 18px',
            borderRadius: '12px',
            border: '1px solid var(--border-color)',
            textAlign: 'center'
          }}>
            <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', display: 'block' }}>
              TIMP RĂMAS (ADAPTAT)
            </span>
            <strong style={{ fontSize: '1.35rem', fontFamily: 'monospace', color: 'var(--text-main)' }}>
              ⏱️ {formatTimer(timeLeftSeconds)}
            </strong>
            {timeLeftSeconds === 0 && (
              <span style={{ display: 'block', fontSize: '0.75rem', marginTop: '4px', color: 'var(--text-muted)' }}>
                Timpul recomandat s-a încheiat — poți continua în ritmul tău
              </span>
            )}
          </div>
        </div>

        {/* Progress Bar */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginTop: '14px' }}>
          <div className="progress-bar-bg" style={{ flex: 1 }}>
            <div className="progress-bar-fill" style={{ width: `${progressPercent}%` }} />
          </div>
          <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-muted)' }}>
            {Math.round(progressPercent)}%
          </span>
        </div>
      </div>

      {/* Collapsible Reading Text Support (keeps screen uncluttered) */}
      {exam.reading_text && (
        <div className="card" style={{ backgroundColor: 'var(--bg-primary)', padding: '16px 20px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px' }}>
            <div>
              <strong style={{ fontSize: '1rem', display: 'block' }}>
                📖 {exam.reading_text.title} {exam.reading_text.source ? `— ${exam.reading_text.source}` : ''}
              </strong>
              <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                {exam.reading_text.author} • Deschide fragmentul oricând ai nevoie să verifici textul
              </span>
            </div>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', alignItems: 'center' }}>
              <AudioPlayer
                text={exam.reading_text.audio_text}
                highlightKey={exam.reading_text.paragraphs.join('\n\n')}
                label="Ascultă textul"
              />
              <button
                type="button"
                className="btn btn-secondary"
                aria-expanded={showReadingText}
                onClick={() => setShowReadingText((prev) => !prev)}
              >
                {showReadingText ? '🙈 Ascunde textul' : '📖 Citește textul'}
              </button>
            </div>
          </div>

          {showReadingText && (
            <div style={{ paddingTop: '14px', marginTop: '14px', borderTop: '1px solid var(--border-color)' }}>
              {exam.reading_text.paragraphs.map((p, pIdx) => (
                <p key={pIdx} style={{ fontSize: '1.02rem', lineHeight: 1.9, marginBottom: '14px', textIndent: '20px' }}>
                  <KaraokeText
                    text={p}
                    highlightKey={exam.reading_text.paragraphs.join('\n\n')}
                    wordOffset={readingParagraphWordOffsets[pIdx]}
                  />
                </p>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Single Active Question Card */}
      <div key={q.id} className="card chunk-card" style={{ marginTop: '8px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px', flexWrap: 'wrap', gap: '8px' }}>
          <span className="badge">{q.section}</span>
          <AudioPlayer
            text={q.audio_prompt || q.prompt}
            highlightKey={q.prompt}
            label="Ascultă cerința"
          />
        </div>

        <p style={{ fontSize: '1.1rem', fontWeight: 600, lineHeight: 1.75, marginBottom: '18px' }}>
          <KaraokeText
            text={expandNounCases(q.prompt)}
            highlightKey={q.prompt}
          />
        </p>

        {/* Multiple choice options */}
        {q.type === 'multiple_choice' && q.options && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {q.options.map((opt, oIdx) => {
              const isSelected = currentAnswer === opt;
              let optionClass = 'option-label';

              if (currentFeedback) {
                if (currentFeedback.isCorrect && isSelected) {
                  optionClass += ' correct';
                } else if (!currentFeedback.isCorrect && isSelected) {
                  optionClass += ' incorrect';
                }
              } else if (isSelected) {
                optionClass += ' selected';
              }

              return (
                <label key={oIdx} className={optionClass}>
                  <input
                    type="radio"
                    name={q.id}
                    checked={isSelected}
                    disabled={Boolean(currentFeedback)}
                    onChange={() => handleSelectOption(q.id, opt)}
                  />
                  <span style={{ fontSize: '1rem' }}>{expandNounCases(opt)}</span>
                </label>
              );
            })}
          </div>
        )}

        {/* Essay textarea */}
        {q.type === 'essay' && (
          <div>
            <textarea
              rows={9}
              placeholder="Scrie aici compunerea ta narativă (respectă Introducerea, Cuprinsul și Încheierea)..."
              value={currentAnswer}
              onChange={(e) => handleEssayChange(q.id, e.target.value)}
              style={{
                width: '100%',
                padding: '14px',
                borderRadius: '12px',
                border: '2px solid var(--border-color)',
                background: 'var(--bg-card)',
                color: 'var(--text-main)',
                fontFamily: 'inherit',
                fontSize: '1rem',
                lineHeight: 1.8,
                resize: 'vertical'
              }}
            />
            <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '8px', fontSize: '0.85rem', flexWrap: 'wrap', gap: '8px' }}>
              <span style={{ color: essayWordCount >= 150 ? 'var(--success-text)' : 'var(--text-muted)', fontWeight: 700 }}>
                Contor cuvinte: {essayWordCount} / minimum 150 {essayWordCount >= 150 ? '✓ (Ai atins limita!)' : ''}
              </span>
              <span style={{ color: 'var(--text-muted)' }}>
                Structură recomandată: 3 alineate clare
              </span>
            </div>
          </div>
        )}

        {checkError && (
          <div style={{
            marginTop: '14px',
            padding: '10px 14px',
            borderRadius: '10px',
            backgroundColor: 'var(--neutral-surface)',
            color: 'var(--text-main)',
            border: '1px solid var(--neutral-border)',
            fontSize: '0.9rem'
          }}>
            {checkError}
          </div>
        )}

        {/* Instant Calm Feedback after answering */}
        {currentFeedback && (
          <div
            style={{
              marginTop: '18px',
              padding: '16px 18px',
              borderRadius: '14px',
              border: `1px solid ${currentFeedback.isCorrect ? 'var(--correct-border)' : 'var(--neutral-border)'}`,
              backgroundColor: currentFeedback.isCorrect ? 'var(--correct-bg)' : 'var(--neutral-surface)',
              color: currentFeedback.isCorrect ? 'var(--correct-text)' : 'var(--text-main)'
            }}
          >
            {currentFeedback.isCorrect && (
              <SuccessCelebration message="Răspuns corect!" />
            )}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px', marginBottom: '8px' }}>
              <strong style={{ fontSize: '1.02rem' }}>
                {currentFeedback.isCorrect
                  ? '✨ Răspuns corect! Foarte bine!'
                  : q.type === 'essay'
                  ? '🌱 Mai poți dezvolta compunerea — este în regulă, poți adăuga idei sau continua'
                  : '🌱 Răspuns greșit — este în regulă, hai să revedem'}
              </strong>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                {!currentFeedback.isCorrect && (
                  <span className="badge-zero" aria-label="0 puncte">0</span>
                )}
                <AudioPlayer
                  text={
                    currentFeedback.isCorrect
                      ? `Răspuns corect! ${currentFeedback.explanation}`
                      : `${q.type === 'essay' ? 'Recomandare pentru compunere.' : 'Răspuns greșit.'} ${
                          q.type !== 'essay' && currentFeedback.correctAnswer
                            ? `Varianta potrivită: ${currentFeedback.correctAnswer}. `
                            : ''
                        }${currentFeedback.explanation}`
                  }
                  label="Ascultă"
                />
              </div>
            </div>

            {!currentFeedback.isCorrect && currentFeedback.correctAnswer && q.type !== 'essay' && (
              <div style={{
                marginBottom: '8px',
                padding: '8px 12px',
                borderRadius: '8px',
                backgroundColor: 'var(--bg-card)',
                border: '1px solid var(--border-color)',
                fontSize: '0.92rem'
              }}>
                <strong>Varianta potrivită:</strong> {expandNounCases(currentFeedback.correctAnswer)}
              </div>
            )}

            <p style={{ fontSize: '0.92rem', margin: 0, lineHeight: 1.65 }}>
              {expandNounCases(currentFeedback.explanation)}
            </p>
          </div>
        )}

        {/* Navigation & Check Actions */}
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginTop: '24px',
          paddingTop: '16px',
          borderTop: '1px solid var(--border-color)',
          gap: '10px',
          flexWrap: 'wrap'
        }}>
          <button
            type="button"
            className="btn btn-secondary"
            disabled={currentIndex === 0 || isChecking || isSubmitting}
            onClick={handlePrevQuestion}
          >
            ⬅️ Întrebarea anterioară
          </button>

          <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
            {!currentFeedback ? (
              <button
                type="button"
                className="btn btn-primary"
                disabled={!hasAnswer || isChecking}
                onClick={() => handleCheckQuestion(q)}
              >
                {isChecking ? 'Se verifică... ⏳' : '✓ Verifică răspunsul'}
              </button>
            ) : currentIndex < totalQuestions - 1 ? (
              <button
                type="button"
                className="btn btn-primary"
                onClick={handleNextQuestion}
              >
                Întrebarea următoare ➔
              </button>
            ) : (
              <button
                type="button"
                className="btn btn-exam"
                disabled={isSubmitting}
                onClick={handleFinishExam}
              >
                {isSubmitting ? 'Se pregătesc recomandările... ⏳' : '📘 Vezi ce poți exersa mai departe ➔'}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
