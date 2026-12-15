import React, { createContext, useContext, useState, useEffect, useRef, useCallback } from 'react';
import { apiFetch, getStudentId, isNewStudent } from '../utils/api';

const AccessibilityContext = createContext();
const STORAGE_KEY = 'dyslexia_preferences';
const SYNC_DELAY_MS = 400;

export const DEFAULT_PREFERENCES = {
  font_family: 'Lexend',
  font_size: 19,
  letter_spacing: 0.08,
  line_height: 1.85,
  color_theme: 'pastel-cream',
  reading_ruler_enabled: true,
  tts_speed: 0.9,
  syllable_highlight: false,
  extra_time_minutes: 60,
  // device-only (not stored by the backend)
  ruler_height: 48,
  ruler_tint: 'yellow',
};

const FONT_STACKS = {
  Lexend: "'Lexend', sans-serif",
  Atkinson: "'Atkinson Hyperlegible', sans-serif",
  OpenDyslexic: "'OpenDyslexic', 'Lexend', sans-serif",
};

function readLocal() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null');
    return saved ? { ...DEFAULT_PREFERENCES, ...saved } : DEFAULT_PREFERENCES;
  } catch {
    return DEFAULT_PREFERENCES;
  }
}

export function AccessibilityProvider({ children }) {
  // localStorage gives an instant first paint; the server copy (per student) then wins,
  // unless the student already changed something before it arrived.
  const [preferences, setPreferences] = useState(readLocal);
  const [serverStatus, setServerStatus] = useState('loading'); // loading | synced | offline
  const [hadLocalSettings] = useState(() => localStorage.getItem(STORAGE_KEY) !== null);
  const touched = useRef(false);
  const syncTimer = useRef(null);

  useEffect(() => {
    let cancelled = false;
    getStudentId();
    if (isNewStudent() && hadLocalSettings) {
      // brand-new profile but settings already saved on this device: keep them and upload
      touched.current = true;
      apiFetch('/api/preferences', { method: 'PUT', body: JSON.stringify(readLocal()) })
        .then((res) => !cancelled && setServerStatus(res.ok ? 'synced' : 'offline'))
        .catch(() => !cancelled && setServerStatus('offline'));
      return () => {
        cancelled = true;
      };
    }
    apiFetch('/api/preferences')
      .then((res) => (res.ok ? res.json() : Promise.reject(new Error(res.status))))
      .then((data) => {
        if (cancelled) return;
        if (!touched.current) setPreferences((prev) => ({ ...prev, ...data }));
        setServerStatus('synced');
      })
      .catch(() => !cancelled && setServerStatus('offline'));
    return () => {
      cancelled = true;
    };
  }, [hadLocalSettings]);

  // Apply theme & typography to the document
  useEffect(() => {
    const root = document.documentElement.style;
    document.body.className = `theme-${preferences.color_theme}`;
    root.setProperty('--font-size', `${preferences.font_size}px`);
    root.setProperty('--letter-spacing', `${preferences.letter_spacing}em`);
    root.setProperty('--line-height', preferences.line_height);
    root.setProperty('--font-family', FONT_STACKS[preferences.font_family] || 'system-ui, sans-serif');
    localStorage.setItem(STORAGE_KEY, JSON.stringify(preferences));
  }, [preferences]);

  useEffect(() => () => clearTimeout(syncTimer.current), []);

  const scheduleSync = useCallback((updated) => {
    // debounce: sliders and repeated A+/A- clicks send one PUT
    clearTimeout(syncTimer.current);
    syncTimer.current = setTimeout(() => {
      apiFetch('/api/preferences', { method: 'PUT', body: JSON.stringify(updated) })
        .then((res) => setServerStatus(res.ok ? 'synced' : 'offline'))
        .catch(() => setServerStatus('offline'));
    }, SYNC_DELAY_MS);
  }, []);

  const updatePreferences = useCallback((patch) => {
    touched.current = true;
    setPreferences((prev) => {
      const updated = { ...prev, ...patch };
      scheduleSync(updated);
      return updated;
    });
  }, [scheduleSync]);

  const updatePreference = useCallback((key, value) => updatePreferences({ [key]: value }), [updatePreferences]);

  const resetPreferences = useCallback(() => updatePreferences(DEFAULT_PREFERENCES), [updatePreferences]);

  return (
    <AccessibilityContext.Provider
      value={{ preferences, updatePreference, updatePreferences, resetPreferences, setPreferences, serverStatus }}
    >
      {children}
    </AccessibilityContext.Provider>
  );
}

export function useAccessibility() {
  return useContext(AccessibilityContext);
}
