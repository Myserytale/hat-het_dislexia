import React, { useState } from 'react';
import AudioPlayer from './AudioPlayer';

const quizCache = new Map();

export default function QuizGenerator({ lessonId }) {

  const [quiz, setQuiz] = useState(
    () => quizCache.get(lessonId) ?? null
  );

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showQuiz, setShowQuiz] = useState(false);

  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [submitted, setSubmitted] = useState(false);
  const [showHint, setShowHint] = useState(false);

  const [score, setScore] = useState(0);
  const [finished, setFinished] = useState(false);


  // Reset quiz progress
  const resetProgress = () => {

    setCurrentIndex(0);
    setSelectedAnswer(null);
    setSubmitted(false);
    setShowHint(false);
    setScore(0);
    setFinished(false);

  };


  // Generate quiz using AI
  const handleGenerate = async (forceNew = false) => {

    if (quiz && !forceNew) {
      setShowQuiz(true);
      return;
    }

    setLoading(true);
    setError(null);

    try {

      const response = await fetch('/api/ai/generate-quiz', {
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

      if (!data.success || !data.questions?.length) {
        throw new Error('Quiz generation failed');
      }

      quizCache.set(lessonId, data);

      setQuiz(data);
      resetProgress();
      setShowQuiz(true);

    } catch {

      setError(
        'Quiz-ul nu a putut fi generat. Încearcă din nou.'
      );

    } finally {

      setLoading(false);

    }
  };


  const currentQuestion = quiz?.questions[currentIndex];

  const totalQuestions = quiz?.questions.length ?? 0;


  // Check selected answer
  const handleSubmit = () => {

    if (selectedAnswer === null || submitted) {
      return;
    }

    if (selectedAnswer === currentQuestion.correct_index) {

      setScore(previousScore => previousScore + 1);

    }

    setSubmitted(true);

  };


  // Navigate to next question
  const handleNext = () => {

    if (!submitted) {
      return;
    }

    if (currentIndex + 1 === totalQuestions) {

      setFinished(true);
      return;

    }

    setCurrentIndex(previousIndex => previousIndex + 1);

    setSelectedAnswer(null);
    setSubmitted(false);
    setShowHint(false);

  };


  return (

    <section
      className="card"
      aria-label="Quiz de exersare"
    >

      {/* Header */}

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
          Quiz de exersare
        </h3>

        <button
          type="button"
          className="btn btn-secondary"
          disabled={loading}
          aria-expanded={showQuiz}
          onClick={() => {

            if (showQuiz) {
              setShowQuiz(false);
            } else {
              handleGenerate();
            }

          }}
        >

          {loading
            ? 'Se generează...'
            : showQuiz
              ? 'Ascunde quiz-ul'
              : quiz
                ? 'Afișează quiz-ul'
                : 'Generează quiz-ul'}

        </button>

      </div>


      {/* Loading and errors */}

      <div role="status" aria-live="polite">

        {loading && (
          <p>Se pregătesc întrebările pentru tine.</p>
        )}

      </div>

      {error && (
        <p role="alert">{error}</p>
      )}


      {/* Quiz content */}

      {showQuiz && quiz && (

        <div style={{ marginTop: '20px' }}>

          <p style={{
            color: 'var(--text-muted)',
            fontSize: '0.85rem'
          }}>
            Întrebări generate cu AI
          </p>


          {/* Final result */}

          {finished ? (

            <div style={{
              textAlign: 'center',
              padding: '24px'
            }}>

              <h3>Ai finalizat quiz-ul!</h3>

              <p style={{
                fontSize: '2rem',
                fontWeight: 800,
                margin: '20px 0'
              }}>

                {score} / {totalQuestions}

              </p>

              <p>

                {score === totalQuestions
                  ? 'Excelent! Ai răspuns corect la toate întrebările.'
                  : 'Bravo pentru efort! Poți continua să exersezi.'}

              </p>

              <div style={{
                display: 'flex',
                justifyContent: 'center',
                flexWrap: 'wrap',
                gap: '12px',
                marginTop: '24px'
              }}>

                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={loading}
                  onClick={resetProgress}
                >

                  Repetă quiz-ul

                </button>

                <button
                  type="button"
                  className="btn btn-primary"
                  disabled={loading}
                  onClick={() => handleGenerate(true)}
                >

                  Generează un quiz nou

                </button>

              </div>

            </div>

          ) : currentQuestion && (

            <div>

              {/* Progress */}

              <p style={{
                fontWeight: 700,
                marginTop: '16px'
              }}>

                Întrebarea {currentIndex + 1} din {totalQuestions}

              </p>

              <div
                className="progress-bar-bg"
                role="progressbar"
                aria-label="Progresul quiz-ului"
                aria-valuemin={0}
                aria-valuemax={totalQuestions}
                aria-valuenow={currentIndex + Number(submitted)}
              >

                <div
                  className="progress-bar-fill"
                  style={{
                    width: `${
                      ((currentIndex + Number(submitted))
                        / totalQuestions) * 100
                    }%`
                  }}
                />

              </div>


              {/* Question */}

              <h4 style={{
                fontSize: '1.15rem',
                marginTop: '24px',
                marginBottom: '16px'
              }}>

                {currentQuestion.question}

              </h4>

              <AudioPlayer
                text={
                  `${currentQuestion.question}. Variante: ${
                    currentQuestion.options.join('; ')
                  }`
                }
                label="Ascultă întrebarea"
              />


              {/* Hint */}

              {!submitted && (

                <div style={{ margin: '16px 0' }}>

                  <button
                    type="button"
                    className="btn btn-secondary"
                    aria-expanded={showHint}
                    onClick={() => setShowHint(previous => !previous)}
                  >

                    {showHint
                      ? 'Ascunde indiciul'
                      : 'Vreau un indiciu'}

                  </button>

                  {showHint && (

                    <div style={{
                      backgroundColor: 'var(--primary-accent-light)',
                      padding: '14px',
                      borderRadius: '12px',
                      marginTop: '12px'
                    }}>

                      {currentQuestion.hint}

                    </div>

                  )}

                </div>

              )}


              {/* Answer options */}

              <div
                role="group"
                aria-label="Variante de răspuns"
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '10px',
                  marginTop: '16px'
                }}
              >

                {currentQuestion.options.map((option, index) => {

                  let className = 'option-label';

                  if (submitted) {

                    if (index === currentQuestion.correct_index) {

                      className += ' correct';

                    } else if (index === selectedAnswer) {

                      className += ' incorrect';

                    }

                  } else if (selectedAnswer === index) {

                    className += ' selected';

                  }

                  return (

                    <label
                      key={index}
                      className={className}
                    >

                      <input
                        type="radio"
                        name={`generated-quiz-${lessonId}-${currentIndex}`}
                        checked={selectedAnswer === index}
                        disabled={submitted}
                        onChange={() => setSelectedAnswer(index)}
                      />

                      <span>{option}</span>

                    </label>

                  );

                })}

              </div>


              {/* Submit or feedback */}

              {!submitted ? (

                <button
                  type="button"
                  className="btn btn-primary"
                  disabled={selectedAnswer === null}
                  style={{ marginTop: '20px' }}
                  onClick={handleSubmit}
                >

                  Verifică răspunsul

                </button>

              ) : (

                <div style={{ marginTop: '20px' }}>

                  <div
                    role="status"
                    style={{
                      padding: '16px',
                      borderRadius: '12px',
                      backgroundColor:
                        selectedAnswer === currentQuestion.correct_index
                          ? 'var(--correct-bg)'
                          : 'var(--neutral-surface)'
                    }}
                  >

                    <strong>

                      {selectedAnswer === currentQuestion.correct_index
                        ? 'Corect! Bravo!'
                        : 'Hai să învățăm împreună.'}

                    </strong>

                    <p style={{ marginTop: '10px' }}>

                      Răspuns corect: {
                        currentQuestion.options[
                          currentQuestion.correct_index
                        ]
                      }

                    </p>

                    <p style={{ marginTop: '10px' }}>

                      {currentQuestion.explanation}

                    </p>

                  </div>

                  <button
                    type="button"
                    className="btn btn-primary"
                    style={{ marginTop: '16px' }}
                    onClick={handleNext}
                  >

                    {currentIndex + 1 === totalQuestions
                      ? 'Vezi rezultatul'
                      : 'Întrebarea următoare'}

                  </button>

                </div>

              )}

            </div>

          )}

        </div>

      )}

    </section>

  );
}