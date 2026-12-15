export const EXAM_LIST = [
  { id: 'sim-a', title: 'Simulare A', year: 2026, description: 'Prima', standard_duration_minutes: 120, accommodated_duration_minutes: 180 },
  { id: 'sim-b', title: 'Simulare B', year: 2026, description: 'A doua', standard_duration_minutes: 120, accommodated_duration_minutes: 180 },
];

export const EXAM = {
  ...EXAM_LIST[0],
  reading_text: { title: 'Textul', author: 'Autor', source: '', paragraphs: ['Radu merge la râu.'], audio_text: 'Radu merge la râu.' },
  questions: [
    { id: 'q1', section: 'Subiectul I', order: 1, points: 30, prompt: '1. Alege varianta.', type: 'multiple_choice', options: ['A. Unu', 'B. Doi'], topic: 't', related_lesson_id: 'l1' },
    { id: 'q2', section: 'Subiectul I', order: 2, points: 30, prompt: '2. Scrie numele.', type: 'short_answer', options: null, topic: 't', related_lesson_id: 'l1' },
    { id: 'q3', section: 'Subiectul II', order: 3, points: 30, prompt: '3. Scrie o compunere.', type: 'essay', options: null, topic: 't', related_lesson_id: 'l2' },
  ],
};

export const RESULT = {
  result_id: 'r1', exam_id: 'sim-a', student_name: 'Ana', total_score: 62.5, max_score: 100, passed: true,
  mistakes_count: 1, feedback_message: 'Bine lucrat!', created_at: '2026-12-01T10:00:00Z', duration_seconds: 3725,
  accommodations_used: { extra_time_minutes: 60 },
  mistakes: [{
    question_id: 'q2', section: 'Subiectul I', prompt: '2. Scrie numele.', user_answer: 'Ion', correct_answer: 'Radu',
    points_lost: 30, rubric_explanation: 'Numele apare în prima frază.', related_lesson_id: 'l1', topic: 'Personaje',
    encouraging_tip: 'Recitește începutul.',
  }],
  recommendations: [{ lesson_id: 'l1', title: 'Textul narativ', category: 'Lectură', reason: 'Ai greșit la personaje.' }],
};

export const HISTORY = {
  attempts: [
    { result_id: 'r1', exam_id: 'sim-a', student_name: 'Ana', total_score: 62.5, max_score: 100, passed: true, mistakes_count: 1, duration_seconds: 3725, created_at: '2026-12-01T10:00:00Z' },
    { result_id: 'r0', exam_id: 'sim-a', student_name: 'Ana', total_score: 40, max_score: 100, passed: false, mistakes_count: 4, duration_seconds: 5000, created_at: '2026-11-20T10:00:00Z' },
  ],
  stats: { attempts: 2, best_score: 62.5, average_score: 51.3, latest_score: 62.5, first_score: 40, improvement: 22.5 },
};

export const LESSON = {
  id: 'l1', title: 'Substantivul', category: 'Morfologie', difficulty: 'Esențial EN', order: 1, summary: 'Rezumat',
  audio_summary: 'Rezumat', tags: [],
  chunks: [
    { chunk_index: 1, title: '1. Ce este?', content: 'Substantivul denumește ființe.', audio_text: 'x', highlight_keywords: ['ființe'], visual_clue: '',
      quick_quiz: { question: 'Care e substantiv?', options: ['Alergați', 'Căldură', 'Frumos'], correct_index: 1, hint: 'Îl poți număra?', explanation: 'Căldură e substantiv.' } },
    { chunk_index: 2, title: '2. Genul', content: 'Genul poate fi masculin.', audio_text: 'y', highlight_keywords: [], visual_clue: '', quick_quiz: null },
  ],
  visual_scheme: {
    title: 'Harta', nodes: [
      { id: 'n1', label: 'SUBSTANTIV', color: '#FDE68A', description: 'Denumește ființe' },
      { id: 'n2', label: 'Gen', color: '#BAE6FD', description: 'Masculin, Feminin, Neutru' },
    ],
    edges: [{ from_node: 'n1', to_node: 'n2', relation: 'are' }],
  },
};
