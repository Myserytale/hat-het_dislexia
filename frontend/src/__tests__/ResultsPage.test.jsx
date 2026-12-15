import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { mockApi } from './setup';
import { RESULT, HISTORY } from './fixtures';
import ResultsPage from '../pages/ResultsPage';
import { AccessibilityProvider } from '../context/AccessibilityContext';

const renderResults = (props) => render(
  <AccessibilityProvider>
    <ResultsPage onGoToLesson={() => {}} onRestartExam={() => {}} {...props} />
  </AccessibilityProvider>,
);

describe('ResultsPage', () => {
  it('shows score, feedback, mistakes and audio buttons', async () => {
    mockApi({ 'GET /api/preferences': {}, 'GET /api/exams/results': HISTORY });
    renderResults({ result: RESULT });
    expect(screen.getByLabelText('Punctaj 62,5 din 100')).toBeTruthy();
    expect(screen.getByText('Bine lucrat!')).toBeTruthy();
    expect(screen.getByText('Radu', { exact: false })).toBeTruthy();
    expect(screen.getByText('−30 p')).toBeTruthy();
    expect(screen.getAllByRole('button', { name: /Ascultă/ }).length).toBeGreaterThanOrEqual(2);
  });

  it('redirects to a recommended lesson', () => {
    mockApi({ 'GET /api/preferences': {}, 'GET /api/exams/results': HISTORY });
    const onGoToLesson = vi.fn();
    renderResults({ result: RESULT, onGoToLesson });
    fireEvent.click(screen.getByRole('button', { name: /Deschide lecția/ }));
    expect(onGoToLesson).toHaveBeenCalledWith('l1');
  });

  it('shows history with stats and reopens an older report', async () => {
    mockApi({
      'GET /api/preferences': {},
      'GET /api/exams/results': HISTORY,
      'GET /api/exams/results/r0': { ...RESULT, result_id: 'r0', total_score: 40, passed: false },
    });
    renderResults({ result: RESULT });
    expect(await screen.findByText('Evoluție: +22,5 puncte')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Deschide raportul/ }));
    await waitFor(() => expect(screen.getByLabelText('Punctaj 40 din 100')).toBeTruthy());
  });

  it('has an empty state when no result is open', async () => {
    mockApi({ 'GET /api/preferences': {}, 'GET /api/exams/results': { attempts: [], stats: { attempts: 0 } } });
    renderResults({ result: null });
    expect(screen.getByText('Niciun raport deschis')).toBeTruthy();
    expect(await screen.findByText(/Încă nu ai terminat nicio simulare/)).toBeTruthy();
  });
});
