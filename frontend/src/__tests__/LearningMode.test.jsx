import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { mockApi } from './setup';
import { LESSON } from './fixtures';
import LearningMode from '../pages/LearningMode';
import SchemaViewer from '../components/SchemaViewer';
import { AccessibilityProvider } from '../context/AccessibilityContext';

const { chunks, visual_scheme, ...SUMMARY } = LESSON;
const PROGRESS = { items: [], completed_lessons: 0, total_lessons: 1, percent_complete: 0, recommended_lessons: [], recommended_completed: 0 };

const setup = () => {
  const calls = mockApi({
    'GET /api/preferences': {},
    'GET /api/lessons': [SUMMARY],
    'GET /api/lessons/l1': LESSON,
    'GET /api/progress': PROGRESS,
    'PUT /api/progress/l1': (b) => ({ lesson_id: 'l1', ...b }),
  });
  render(<AccessibilityProvider><LearningMode /></AccessibilityProvider>);
  return calls;
};

describe('LearningMode', () => {
  it('opens a lesson and navigates chunks, saving progress', async () => {
    const calls = setup();
    fireEvent.click(await screen.findByRole('button', { name: /Deschide lecția/, description: 'Substantivul' }));
    expect(await screen.findByText('1. Ce este?')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Pasul următor/ }));
    expect(await screen.findByText('2. Genul')).toBeTruthy();
    await waitFor(() => expect(calls.find((c) => c.method === 'PUT')?.body.completed_chunks).toEqual([1]));
  });

  it('quiz shows a hint first and reveals the answer only after a second wrong attempt', async () => {
    setup();
    fireEvent.click(await screen.findByRole('button', { name: /Deschide lecția/, description: 'Substantivul' }));
    await screen.findByText(/Care e substantiv\?/);
    fireEvent.click(screen.getByText('Alergați'));
    fireEvent.click(screen.getByRole('button', { name: 'Verifică răspunsul' }));
    expect(screen.getByText(/Îl poți număra\?/)).toBeTruthy();
    expect(screen.queryByText('Căldură e substantiv.')).toBeNull();

    fireEvent.click(screen.getByRole('button', { name: /Încearcă din nou/ }));
    fireEvent.click(screen.getByText('Frumos'));
    fireEvent.click(screen.getByRole('button', { name: 'Verifică răspunsul' }));
    expect(screen.getByText('Căldură e substantiv.')).toBeTruthy();
  });

  it('searches lessons through the API', async () => {
    const calls = setup();
    await screen.findByText('Substantivul');
    fireEvent.change(screen.getByLabelText(/Caută o lecție/), { target: { value: 'gen' } });
    await waitFor(() => expect(calls.some((c) => c.path === '/api/lessons?q=gen')).toBe(true), { timeout: 2000 });
  });
});

describe('SchemaViewer', () => {
  it('renders edges with node labels (not ids) and opens node details', () => {
    mockApi({ 'GET /api/preferences': {} });
    render(<AccessibilityProvider><SchemaViewer scheme={visual_scheme} /></AccessibilityProvider>);
    expect(screen.queryByText(/n1/)).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: /^Gen/ }));
    const details = screen.getByRole('region', { name: /Detalii: Gen/ });
    expect(details.textContent).toContain('SUBSTANTIV are Gen');
  });
});
