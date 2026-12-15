import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import { mockApi } from './setup';
import { EXAM, EXAM_LIST, RESULT } from './fixtures';
import ExamMode, { countWords, formatTimer } from '../pages/ExamMode';
import { AccessibilityProvider } from '../context/AccessibilityContext';

const api = (extra = {}) => mockApi({
  'GET /api/preferences': {},
  'GET /api/exams': EXAM_LIST,
  'GET /api/exams/sim-a': EXAM,
  'POST /api/exams/submit': RESULT,
  ...extra,
});
const renderExam = (props = {}) => render(
  <AccessibilityProvider><ExamMode onExamSubmitted={() => {}} {...props} /></AccessibilityProvider>,
);
const start = async () => {
  fireEvent.click(await screen.findByRole('button', { name: /Încep simularea/ }));
  await screen.findByRole('navigation', { name: 'Navigare între întrebări' });
};

describe('helpers', () => {
  it('formats the timer as HH:MM:SS and never negative', () => {
    expect(formatTimer(3 * 3600 + 5)).toBe('03:00:05');
    expect(formatTimer(-4)).toBe('00:00:00');
  });
  it('counts words like the backend scorer (hyphenated words count once, punctuation ignored)', () => {
    expect(countWords('S-a dus la râu , apoi  acasă.\n\nGata!')).toBe(7);
    expect(countWords('   ')).toBe(0);
  });
});

describe('ExamMode', () => {
  it('lists simulations and shows total time with CES extra time', async () => {
    api();
    renderExam();
    expect(await screen.findByText('Simulare B')).toBeTruthy();
    fireEvent.change(screen.getByLabelText('3. Timp suplimentar (CES)'), { target: { value: '45' } });
    expect(screen.getByText('165 minute')).toBeTruthy();
  });

  it('renders short answer input and a live essay word count', async () => {
    api();
    renderExam();
    await start();
    fireEvent.click(screen.getByRole('button', { name: /Întrebarea 2,/ }));
    fireEvent.change(screen.getByLabelText('Răspunsul tău'), { target: { value: 'Radu' } });
    expect(screen.getByRole('button', { name: 'Întrebarea 2, ai răspuns' })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Întrebarea 3,/ }));
    fireEvent.change(screen.getByLabelText('Compunerea ta'), { target: { value: 'Unu doi trei' } });
    expect(screen.getByText(/3 cuvinte \/ minimum 150/)).toBeTruthy();
  });

  it('auto-saves to localStorage and offers to resume', async () => {
    api();
    const { unmount } = renderExam();
    await start();
    fireEvent.click(screen.getByRole('button', { name: /Întrebarea 2,/ }));
    fireEvent.change(screen.getByLabelText('Răspunsul tău'), { target: { value: 'Radu' } });
    expect(JSON.parse(localStorage.getItem('hh_exam_draft_sim-a')).answers.q2).toBe('Radu');
    unmount();

    renderExam();
    fireEvent.click(await screen.findByRole('button', { name: /Continuă simularea/ }));
    await screen.findByRole('navigation', { name: 'Navigare între întrebări' });
    expect(screen.getByLabelText('Răspunsul tău').value).toBe('Radu');
  });

  it('confirms in an in-app dialog, then submits duration and accommodations', async () => {
    const calls = api();
    let submitted = null;
    renderExam({ onExamSubmitted: (r) => { submitted = r; } });
    await start();
    fireEvent.click(screen.getByLabelText('A. Unu'));
    fireEvent.click(screen.getByRole('button', { name: '📨 Trimite lucrarea' }));
    expect(screen.getByText(/cerințe fără răspuns/).textContent).toContain('2');
    fireEvent.click(screen.getByRole('button', { name: 'Da, trimit lucrarea' }));
    await waitFor(() => expect(submitted).toEqual(RESULT));
    const body = calls.find((c) => c.method === 'POST').body;
    expect(body).toMatchObject({ exam_id: 'sim-a', answers: { q1: 'A. Unu' }, accommodations_used: { auto_submitted: false } });
    expect(body.duration_seconds).toBeGreaterThanOrEqual(0);
    expect(localStorage.getItem('hh_exam_draft_sim-a')).toBeNull();
  });

  it('auto-submits when the time runs out', async () => {
    const calls = api();
    localStorage.setItem('hh_exam_draft_sim-a', JSON.stringify({
      answers: { q1: 'B. Doi' }, currentIndex: 0, timeLeft: 1, totalSeconds: 7200, extraMinutes: 0,
    }));
    renderExam();
    fireEvent.click(await screen.findByRole('button', { name: /Continuă simularea/ }));
    await waitFor(() => expect(calls.some((c) => c.method === 'POST')).toBe(true), { timeout: 3000 });
    expect(calls.find((c) => c.method === 'POST').body.accommodations_used.auto_submitted).toBe(true);
  });

  it('keeps answers and offers a retry when submission fails', async () => {
    api({ 'POST /api/exams/submit': undefined });
    renderExam();
    await start();
    fireEvent.click(screen.getByLabelText('B. Doi'));
    fireEvent.click(screen.getByRole('button', { name: '📨 Trimite lucrarea' }));
    await act(async () => fireEvent.click(screen.getByRole('button', { name: 'Da, trimit lucrarea' })));
    expect(await screen.findByRole('button', { name: /Trimite din nou/ })).toBeTruthy();
    expect(JSON.parse(localStorage.getItem('hh_exam_draft_sim-a')).answers.q1).toBe('B. Doi');
  });
});
