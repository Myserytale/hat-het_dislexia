import React, { useState, useEffect, useCallback, useRef } from 'react';
import AudioPlayer from '../components/AudioPlayer';
import KaraokeText from '../components/KaraokeText';
import SchemaViewer from '../components/SchemaViewer';
import SuccessCelebration from '../components/SuccessCelebration';
import AiTutorDrawer from '../components/AiTutorDrawer';
import TextSimplifier from '../components/TextSimplifier';
import SummaryGenerator from '../components/SummaryGenerator';
import QuizGenerator from '../components/QuizGenerator';
import SchemaGenerator from '../components/SchemaGenerator';
import { expandNounCases, formatDifficultyLabel } from '../utils/textFormatters';
import { apiFetch } from '../utils/api';
import SyllableText from '../components/SyllableText';
import { useAccessibility } from '../context/AccessibilityContext';

const MAX_WRONG_BEFORE_REVEAL = 2;
const emptyProgress = { completed_chunks: [], quiz_scores: {}, completed: false };

export default function LearningMode({ preselectedLessonId, onSelectLesson }) {
  const [lessons, setLessons] = useState([]);
  const [selectedLesson, setSelectedLesson] = useState(null);
  const [currentChunkIndex, setCurrentChunkIndex] = useState(0);
  const [selectedQuizAnswer, setSelectedQuizAnswer] = useState(null);
  const [quizSubmitted, setQuizSubmitted] = useState(false);
  const [showQuizHint, setShowQuizHint] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [wrongAttempts, setWrongAttempts] = useState(0);
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('');
  const [categories, setCategories] = useState([]);
  const [listLoading, setListLoading] = useState(false);
  const [progress, setProgress] = useState({}); // lesson_id -> progress item
  const [overview, setOverview] = useState(null);
  const firstLoad = useRef(true);
  const { preferences } = useAccessibility();

  const loadProgress = useCallback(() => {
    apiFetch('/api/progress')
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (!data) return;
        setOverview(data);
        setProgress(Object.fromEntries(data.items.map((item) => [item.lesson_id, item])));
      })
      .catch(() => {});
  }, []);

  useEffect(() => { loadProgress(); }, [loadProgress]);

  const progressRef = useRef(progress);
  progressRef.current = progress;

  const saveProgress = useCallback((lessonId, patch) => {
    const current = progressRef.current[lessonId] || emptyProgress;
    const next = {
      lesson_id: lessonId,
      completed_chunks: [...new Set([...(current.completed_chunks || []), ...(patch.completed_chunks || [])])].sort((a, b) => a - b),
      quiz_scores: { ...(current.quiz_scores || {}), ...(patch.quiz_scores || {}) },
      completed: Boolean(current.completed || patch.completed),
    };
    progressRef.current = { ...progressRef.current, [lessonId]: next };
    setProgress(progressRef.current);
    apiFetch(`/api/progress/${lessonId}`, {
      method: 'PUT',
      body: JSON.stringify({ completed_chunks: next.completed_chunks, quiz_scores: next.quiz_scores, completed: next.completed }),
    })
      .then((res) => res.ok && patch.completed && loadProgress())
      .catch(() => {});
  }, [loadProgress]);

  const loadLesson = useCallback((id) => {
    setLoading(true);
    setError(null);
    fetch(`/api/lessons/${id}`)
      .then((res) => {
        if (!res.ok) throw new Error('Lecția nu a putut fi încărcată.');
        return res.json();
      })
      .then((data) => {
        setSelectedLesson(data);
        setCurrentChunkIndex(0);
        setSelectedQuizAnswer(null);
        setQuizSubmitted(false);
        setShowQuizHint(false);
        setWrongAttempts(0);
        setLoading(false);
      })
      .catch(() => {
        setError('Nu am putut încărca lecția. Verifică conexiunea cu serverul și reîncearcă.');
        setLoading(false);
      });
  }, []);

  const fetchLessons = useCallback(() => {
    if (firstLoad.current) setLoading(true); else setListLoading(true);
    setError(null);
    const params = new URLSearchParams();
    if (query.trim()) params.set('q', query.trim());
    if (category) params.set('category', category);
    fetch(`/api/lessons${params.toString() ? `?${params}` : ''}`)
      .then((res) => {
        if (!res.ok) throw new Error('Lecțiile nu au putut fi încărcate.');
        return res.json();
      })
      .then((data) => {
        setLessons(data);
        if (firstLoad.current) {
          setCategories([...new Set(data.map((l) => l.category))]);
          firstLoad.current = false;
        }
        setListLoading(false);
        if (!preselectedLessonId) {
          setLoading(false);
        }
      })
      .catch(() => {
        setError('Nu am putut încărca lecțiile. Verifică dacă serverul backend rulează.');
        setLoading(false);
        setListLoading(false);
      });
  }, [preselectedLessonId, query, category]);

  useEffect(() => {
    // debounce typing in the search box
    const timer = setTimeout(fetchLessons, firstLoad.current ? 0 : 300);
    return () => clearTimeout(timer);
  }, [fetchLessons]);

  useEffect(() => {
    if (preselectedLessonId) {
      loadLesson(preselectedLessonId);
    } else {
      setSelectedLesson(null);
    }
  }, [preselectedLessonId, loadLesson]);

  const handleOpenLesson = (id) => {
    onSelectLesson?.(id);
    loadLesson(id);
  };

  const handleCloseLesson = () => {
    setSelectedLesson(null);
    onSelectLesson?.(null);
  };

  const markChunkDone = () => {
    const chunk = selectedLesson?.chunks[currentChunkIndex];
    if (chunk) saveProgress(selectedLesson.id, { completed_chunks: [chunk.chunk_index] });
  };

  const handleFinishLesson = () => {
    saveProgress(selectedLesson.id, {
      completed_chunks: selectedLesson.chunks.map((c) => c.chunk_index),
      completed: true,
    });
    handleCloseLesson();
  };

  const handleCheckQuiz = (chunk) => {
    const correct = selectedQuizAnswer === chunk.quick_quiz.correct_index;
    setQuizSubmitted(true);
    if (!correct) {
      setWrongAttempts((n) => n + 1);
      setShowQuizHint(true);
    }
    saveProgress(selectedLesson.id, { quiz_scores: { [chunk.chunk_index]: correct && wrongAttempts === 0 } });
  };

  const handleNextChunk = () => {
    if (selectedLesson && currentChunkIndex < selectedLesson.chunks.length - 1) {
      markChunkDone();
      setCurrentChunkIndex((prev) => prev + 1);
      setSelectedQuizAnswer(null);
      setQuizSubmitted(false);
      setShowQuizHint(false);
      setWrongAttempts(0);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  const handlePrevChunk = () => {
    if (currentChunkIndex > 0) {
      setCurrentChunkIndex((prev) => prev - 1);
      setSelectedQuizAnswer(null);
      setQuizSubmitted(false);
      setShowQuizHint(false);
      setWrongAttempts(0);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  const handleRetryQuiz = () => {
    setSelectedQuizAnswer(null);
    setQuizSubmitted(false);
  };

  const lessonProgressLabel = (lesson) => {
    const item = progress[lesson.id];
    if (item?.completed) return '✓ Finalizată';
    if (item?.completed_chunks?.length) return `În lucru: ${item.completed_chunks.length} pași`;
    return null;
  };

  if (loading) {
    return (
      <div
        className="card"
        style={{ textAlign: 'center', padding: '40px' }}
      >
        Se încarcă lecțiile... ⏳
      </div>
    );
  }

  if (error) {
    return (
      <div
        className="card"
        style={{ textAlign: 'center', padding: '32px' }}
      >
        <p style={{ marginBottom: '16px', fontWeight: 600 }}>
          {error}
        </p>

        <button
          className="btn btn-primary"
          onClick={fetchLessons}
        >
          🔄 Reîncearcă
        </button>
      </div>
    );
  }

  // 1. LESSON DETAIL VIEW
  if (selectedLesson) {
    const chunk = selectedLesson.chunks[currentChunkIndex];
    const totalChunks = selectedLesson.chunks.length;
    const progressPercent = ((currentChunkIndex + 1) / totalChunks) * 100;

    return (
      <div>

        {/* Navigation bar */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          marginBottom: '16px',
          flexWrap: 'wrap',
          gap: '8px'
        }}>
          <button
            className="btn btn-secondary"
            onClick={handleCloseLesson}
          >
            ⬅️ Înapoi la toate lecțiile
          </button>

          <span className="badge">
            {selectedLesson.category}
          </span>
        </div>

        {/* Lesson Title & Progress */}
        <div className="card">
          <div style={{
            display: 'flex',
            alignItems: 'flex-start',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '10px',
            marginBottom: '6px'
          }}>
            <h2 style={{
              fontSize: '1.4rem',
              fontWeight: 800
            }}>
              {selectedLesson.title}
            </h2>

            {(selectedLesson.audio_summary || selectedLesson.summary) && (
              <AudioPlayer
                text={selectedLesson.audio_summary || selectedLesson.summary}
                highlightKey={selectedLesson.summary}
                label="Rezumat audio"
              />
            )}
          </div>

          <p style={{
            color: 'var(--text-muted)',
            fontSize: '0.9rem',
            marginBottom: '14px'
          }}>
            <KaraokeText
              text={expandNounCases(selectedLesson.summary)}
              highlightKey={selectedLesson.summary}
            />
          </p>

          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px'
          }}>
            <span style={{
              fontSize: '0.85rem',
              fontWeight: 700,
              minWidth: '100px'
            }}>
              Pasul {currentChunkIndex + 1} din {totalChunks}
            </span>

            <div className="progress-bar-bg" style={{ flex: 1 }}>
              <div
                className="progress-bar-fill"
                style={{ width: `${progressPercent}%` }}
              />
            </div>
          </div>
        </div>

        {/* Current Chunk Content Card */}
        {chunk && (() => {
          const quiz = chunk.quick_quiz;
          const isCorrect = quiz && selectedQuizAnswer === quiz.correct_index;
          const revealAnswer = quizSubmitted && (isCorrect || wrongAttempts >= MAX_WRONG_BEFORE_REVEAL);
          return (
          <div className="card chunk-card">

            <div style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '10px',
              marginBottom: '14px'
            }}>
              <h3 style={{
                fontSize: '1.25rem',
                fontWeight: 700,
                color: 'var(--text-main)'
              }}>
                {chunk.title}
              </h3>

              <AudioPlayer
                text={chunk.audio_text || chunk.content}
                highlightKey={chunk.content}
                label="Ascultă explicația"
              />
            </div>

            {/* Visual clue if present */}
            {chunk.visual_clue && (
              <div style={{
                background: 'var(--primary-accent-light)',
                padding: '10px 16px',
                borderRadius: '12px',
                marginBottom: '16px',
                fontWeight: 600,
                fontSize: '1rem',
                display: 'inline-block'
              }}>
                {expandNounCases(chunk.visual_clue)}
              </div>
            )}

            {/* AI Text Simplifier */}
            <TextSimplifier
              key={`${selectedLesson.id}-${currentChunkIndex}`}
              text={expandNounCases(chunk.content)}
            />

            {/* Keywords */}
            {chunk.highlight_keywords && chunk.highlight_keywords.length > 0 && (
              <div style={{
                margin: '14px 0',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                flexWrap: 'wrap'
              }}>
                <span style={{
                  fontSize: '0.85rem',
                  fontWeight: 700
                }}>
                  Cuvinte-cheie:
                </span>

                {chunk.highlight_keywords.map((kw, i) => (
                  <span key={i} className="keyword-tag">
                    {preferences.syllable_highlight
                      ? <SyllableText text={expandNounCases(kw)} />
                      : expandNounCases(kw)}
                  </span>
                ))}
              </div>
            )}

            {/* Quick Mini Quiz for chunk */}
            {chunk.quick_quiz && (
              <div style={{
                marginTop: '24px',
                padding: '18px',
                backgroundColor: 'var(--bg-primary)',
                borderRadius: '14px',
                border: '1px solid var(--border-color)'
              }}>

                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: '8px',
                  marginBottom: '10px'
                }}>
                  <h4 style={{
                    fontSize: '1rem',
                    fontWeight: 700,
                    display: 'flex',
                    alignItems: 'center',
                    gap: '6px',
                    margin: 0
                  }}>
                    <span>🎯</span>
                    Verificare rapidă: {expandNounCases(chunk.quick_quiz.question)}
                  </h4>

                  <AudioPlayer
                    text={`${chunk.quick_quiz.question}. Variante: ${chunk.quick_quiz.options.join('; ')}`}
                    label="Ascultă întrebarea"
                  />
                </div>

                {chunk.quick_quiz.hint && !quizSubmitted && (
                  <div style={{ marginBottom: '12px' }}>

                    <button
                      type="button"
                      className="btn btn-secondary"
                      style={{
                        padding: '4px 12px',
                        fontSize: '0.82rem'
                      }}
                      onClick={() => setShowQuizHint((prev) => !prev)}
                    >
                      {showQuizHint
                        ? '🙈 Ascunde indiciul'
                        : '💡 Vreau un indiciu'}
                    </button>

                    {showQuizHint && (
                      <div style={{
                        marginTop: '8px',
                        padding: '10px 14px',
                        borderRadius: '10px',
                        backgroundColor: 'var(--primary-accent-light)',
                        color: 'var(--text-main)',
                        border: '1px solid var(--border-color)',
                        fontSize: '0.9rem'
                      }}>
                        <strong>Indiciu:</strong>{' '}
                        {expandNounCases(chunk.quick_quiz.hint)}
                      </div>
                    )}

                  </div>
                )}

                <div style={{
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '8px'
                }}>

                  {chunk.quick_quiz.options.map((opt, optIdx) => {
                    let className = 'option-label';

                    if (revealAnswer && optIdx === chunk.quick_quiz.correct_index) {
                      className += ' correct';
                    } else if (quizSubmitted && selectedQuizAnswer === optIdx) {
                      className += ' incorrect';
                    } else if (selectedQuizAnswer === optIdx) {
                      className += ' selected';
                    }

                    return (
                      <label key={optIdx} className={className}>
                        <input
                          type="radio"
                          name={`quiz-${chunk.chunk_index}`}
                          checked={selectedQuizAnswer === optIdx}
                          disabled={quizSubmitted}
                          onChange={() => {
                            if (!quizSubmitted) {
                              setSelectedQuizAnswer(optIdx);
                            }
                          }}
                        />

                        <span>{expandNounCases(opt)}</span>
                      </label>
                    );
                  })}

                </div>

                {!quizSubmitted ? (
                  <button
                    className="btn btn-primary"
                    style={{ marginTop: '10px' }}
                    disabled={selectedQuizAnswer === null}
                    onClick={() => handleCheckQuiz(chunk)}
                  >
                    Verifică răspunsul
                  </button>
                ) : (
                  <div style={{
                    marginTop: '12px',
                    padding: '12px 14px',
                    borderRadius: '10px',
                    border: `1px solid ${
                      selectedQuizAnswer === chunk.quick_quiz.correct_index
                        ? 'var(--correct-border)'
                        : 'var(--neutral-border)'
                    }`,
                    backgroundColor:
                      selectedQuizAnswer === chunk.quick_quiz.correct_index
                        ? 'var(--correct-bg)'
                        : 'var(--neutral-surface)',
                    color:
                      selectedQuizAnswer === chunk.quick_quiz.correct_index
                        ? 'var(--correct-text)'
                        : 'var(--text-main)'
                  }}>

                    {isCorrect && (
                      <SuccessCelebration message="Corect! Excelent!" />
                    )}

                    <div role="status">
                      {isCorrect && <><strong>✨ Corect! Excelent!</strong>{' '}{expandNounCases(quiz.explanation)}</>}
                      {!isCorrect && !revealAnswer && (
                        <>
                          <strong>🌱 Aproape! Mai încearcă o dată.</strong>{' '}
                          {quiz.hint && <>Indiciu: {expandNounCases(quiz.hint)}</>}
                        </>
                      )}
                      {!isCorrect && revealAnswer && (
                        <><strong>🌱 Hai să revedem împreună:</strong>{' '}{expandNounCases(quiz.explanation)}</>
                      )}
                    </div>

                    {!isCorrect && !revealAnswer && (
                      <button
                        type="button"
                        className="btn btn-secondary"
                        style={{
                          marginTop: '10px',
                          padding: '6px 14px',
                          fontSize: '0.85rem'
                        }}
                        onClick={handleRetryQuiz}
                      >
                        🔄 Încearcă din nou
                      </button>
                    )}

                  </div>
                )}

              </div>
            )}

            {/* Stepper buttons */}
            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              marginTop: '24px',
              paddingTop: '16px',
              borderTop: '1px solid var(--border-color)',
              gap: '10px',
              flexWrap: 'wrap'
            }}>
              <button
                className="btn btn-secondary"
                disabled={currentChunkIndex === 0}
                onClick={handlePrevChunk}
              >
                ⬅️ Pasul anterior
              </button>

              {currentChunkIndex < totalChunks - 1 ? (
                <button
                  className="btn btn-primary"
                  onClick={handleNextChunk}
                >
                  Pasul următor ➔
                </button>
              ) : (
                <button
                  className="btn btn-exam"
                  onClick={handleFinishLesson}
                >
                  ✓ Am terminat lecția!
                </button>
              )}
            </div>

          </div>
          );
        })()}

        {/* AI Summary Generator */}
        <SummaryGenerator
          key={`summary-${selectedLesson.id}`}
          lessonId={selectedLesson.id}
        />

        {/* AI Quiz Generator */}
        <QuizGenerator
          key={`quiz-${selectedLesson.id}`}
          lessonId={selectedLesson.id}
        />

        {/* AI Schema Generator */}
        <SchemaGenerator
          key={`schema-${selectedLesson.id}`}
          lessonId={selectedLesson.id}
        />

        {/* Visual Mindmap Scheme */}
        {selectedLesson.visual_scheme && (
          <SchemaViewer scheme={selectedLesson.visual_scheme} />
        )}

        {/* AI Tutor Assistant Drawer */}
        <AiTutorDrawer
          currentTopic={selectedLesson.title}
          contextType="lesson"
          contextId={selectedLesson.id}
        />

      </div>
    );
  }

  // 2. LESSONS CATALOG VIEW
  return (
    <div>

      <div style={{ marginBottom: '20px' }}>
        <h2 style={{
          fontSize: '1.6rem',
          fontWeight: 800,
          marginBottom: '6px'
        }}>
          📘 Lecții pentru Evaluarea Națională
        </h2>

        <p style={{
          color: 'var(--text-muted)',
          fontSize: '0.95rem'
        }}>
          Alege un capitol pentru a-l parcurge în pași mici,
          cu explicații audio și scheme vizuale.
        </p>

        {overview && (
          <div style={{ marginTop: '12px', display: 'flex', alignItems: 'center', gap: '12px' }}>
            <span style={{ fontSize: '0.9rem', fontWeight: 700 }}>
              Progresul tău: {overview.completed_lessons} din {overview.total_lessons} lecții
            </span>
            <div className="progress-bar-bg" style={{ flex: 1, maxWidth: '320px' }}
              role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={overview.percent_complete}
              aria-label="Lecții terminate">
              <div className="progress-bar-fill" style={{ width: `${overview.percent_complete}%` }} />
            </div>
          </div>
        )}
      </div>

      <div role="search" style={{ marginBottom: '18px' }}>
        <label htmlFor="lesson-search" style={{ display: 'block', fontWeight: 700, marginBottom: '6px' }}>
          🔍 Caută o lecție
        </label>
        <input
          id="lesson-search"
          type="search"
          value={query}
          maxLength={100}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="ex: verb, silaba, virgula..."
          style={{
            width: '100%', maxWidth: '480px', padding: '10px 14px', minHeight: '48px', borderRadius: '10px',
            border: '1px solid var(--border-color)', background: 'var(--bg-card)', color: 'var(--text-main)', fontFamily: 'inherit',
          }}
        />
        <div role="group" aria-label="Filtrează după categorie" style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginTop: '10px' }}>
          {['', ...categories].map((cat) => (
            <button
              key={cat || 'all'}
              type="button"
              className={`btn ${category === cat ? 'btn-primary' : 'btn-secondary'}`}
              style={{ padding: '6px 14px', borderRadius: '999px' }}
              aria-pressed={category === cat}
              onClick={() => setCategory(cat)}
            >
              {cat || 'Toate'}
            </button>
          ))}
        </div>
      </div>

      <p role="status" aria-live="polite" style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
        {listLoading ? 'Se caută...' : `${lessons.length} ${lessons.length === 1 ? 'lecție găsită' : 'lecții găsite'}`}
      </p>
      {!listLoading && lessons.length === 0 && (
        <div className="card" style={{ textAlign: 'center' }}>
          Nu am găsit nicio lecție. Încearcă alt cuvânt sau alege „Toate”.
        </div>
      )}

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))',
        gap: '18px'
      }}>

        {lessons.map((lesson) => (
          <div
            key={lesson.id}
            role="button"
            tabIndex={0}
            className="card"
            style={{
              display: 'flex',
              flexDirection: 'column',
              cursor: 'pointer',
              transition: 'transform 0.15s ease'
            }}
            onClick={() => handleOpenLesson(lesson.id)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                handleOpenLesson(lesson.id);
              }
            }}
          >

            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginBottom: '10px',
              gap: '8px',
              flexWrap: 'wrap'
            }}>
              <span className="badge">
                {lesson.category}
              </span>

              <span style={{
                fontSize: '0.8rem',
                color: 'var(--text-muted)'
              }}>
                {lessonProgressLabel(lesson) || formatDifficultyLabel(lesson.difficulty)}
              </span>
            </div>

            <h3 style={{
              fontSize: '1.15rem',
              fontWeight: 700,
              marginBottom: '8px'
            }}>
              {lesson.title}
            </h3>

            <p style={{
              color: 'var(--text-muted)',
              fontSize: '0.88rem',
              flex: 1,
              marginBottom: '16px'
            }}>
              {expandNounCases(lesson.summary)}
            </p>

            <button
              type="button"
              className="btn btn-soft"
              style={{ width: '100%' }}
              onClick={(e) => {
                e.stopPropagation();
                handleOpenLesson(lesson.id);
              }}
            >
              Deschide lecția ➔
            </button>

          </div>
        ))}

      </div>

      {/* AI Tutor Assistant Drawer */}
      <AiTutorDrawer contextType="lesson" />

    </div>
  );
}