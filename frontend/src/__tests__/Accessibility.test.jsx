import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { mockApi } from './setup';
import AccessibilityBar from '../components/AccessibilityBar';
import { AccessibilityProvider } from '../context/AccessibilityContext';

const renderBar = (props) => render(<AccessibilityProvider><AccessibilityBar {...props} /></AccessibilityProvider>);
const SERVER = { font_family: 'Atkinson', font_size: 22, letter_spacing: 0.1, line_height: 2, color_theme: 'pastel-mint',
  reading_ruler_enabled: false, tts_speed: 0.9, extra_time_minutes: 30, syllable_highlight: false };

describe('AccessibilityContext + AccessibilityBar', () => {
  it('hydrates from GET /api/preferences and applies theme and font size', async () => {
    localStorage.setItem('hh_student_id', 'student1');
    mockApi({ 'GET /api/preferences': SERVER });
    renderBar();
    await waitFor(() => expect(document.body.className).toBe('theme-pastel-mint'));
    expect(document.documentElement.style.getPropertyValue('--font-size')).toBe('22px');
  });

  it('PUTs changes (debounced) with the student header', async () => {
    localStorage.setItem('hh_student_id', 'student1');
    const calls = mockApi({ 'GET /api/preferences': SERVER, 'PUT /api/preferences': (b) => b });
    renderBar();
    await waitFor(() => expect(screen.getByText('22px')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: /Mărește fontul/ }));
    fireEvent.click(screen.getByRole('button', { name: /Silabe/ }));
    await waitFor(() => expect(calls.some((c) => c.method === 'PUT')).toBe(true), { timeout: 2000 });
    const puts = calls.filter((c) => c.method === 'PUT');
    expect(puts).toHaveLength(1); // two quick changes -> one request
    expect(puts[0].body).toMatchObject({ font_size: 23, syllable_highlight: true });
    expect(puts[0].headers['X-Student-Id']).toBe('student1');
  });

  it('changes theme, spacing and ruler through labelled controls', async () => {
    mockApi({ 'GET /api/preferences': {}, 'PUT /api/preferences': (b) => b });
    renderBar();
    fireEvent.click(screen.getByRole('button', { name: /Culori, Font/ }));
    fireEvent.change(screen.getByLabelText('🎨 Paletă pastel'), { target: { value: 'pastel-dark' } });
    fireEvent.change(screen.getByLabelText(/Spațiere între litere/), { target: { value: '0.2' } });
    expect(document.body.className).toBe('theme-pastel-dark');
    expect(document.documentElement.style.getPropertyValue('--letter-spacing')).toBe('0.2em');
    expect(screen.getByLabelText(/Înălțimea riglei/)).toBeTruthy();
  });

  it('locks the CES extra time while an exam is running', () => {
    mockApi({ 'GET /api/preferences': {} });
    renderBar({ examMode: true });
    fireEvent.click(screen.getByRole('button', { name: /Culori, Font/ }));
    expect(screen.getByLabelText(/Timp suplimentar la examen/).disabled).toBe(true);
  });

  it('keeps working offline with local settings', async () => {
    mockApi({});
    renderBar();
    fireEvent.click(screen.getByRole('button', { name: /Mărește fontul/ }));
    expect(JSON.parse(localStorage.getItem('dyslexia_preferences')).font_size).toBe(20);
  });
});
