import React, { useState } from 'react';
import { useAccessibility } from '../context/AccessibilityContext';

const THEME_LABELS = {
  'pastel-cream': 'Crem Cald',
  'pastel-mint': 'Verde Mentă',
  'pastel-peach': 'Piersică Pal',
  'pastel-sky': 'Albastru Cer',
  'pastel-dark': 'Mod Noapte',
};

// Bounds mirror the backend validation (UserPreferences)
const FONT_MIN = 14;
const FONT_MAX = 32;

const fieldStyle = {
  width: '100%', padding: '8px', borderRadius: '8px', border: '1px solid var(--border-color)',
  background: 'var(--bg-card)', color: 'var(--text-main)', fontFamily: 'inherit', minHeight: '44px',
};
const labelStyle = { fontSize: '0.85rem', fontWeight: 600, display: 'block', marginBottom: '4px' };

export default function AccessibilityBar({ examMode = false }) {
  const { preferences, updatePreference, resetPreferences } = useAccessibility();
  const [isOpen, setIsOpen] = useState(false);

  const activeThemeLabel = THEME_LABELS[preferences.color_theme] || 'Crem Cald';

  return (
    <div className="accessibility-bar" role="region" aria-label="Setări de accesibilitate">
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
        <span style={{ fontSize: '1.2rem' }} aria-hidden="true">👁️</span>
        <strong style={{ fontSize: '0.95rem' }}>Adaptare vizuală:</strong>
        <span className="badge">Temă: {activeThemeLabel}</span>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
          <button
            className="btn btn-secondary"
            style={{ padding: '6px 12px' }}
            onClick={() => updatePreference('font_size', Math.max(FONT_MIN, preferences.font_size - 1))}
            disabled={preferences.font_size <= FONT_MIN}
            aria-label="A- Micșorează fontul"
          >
            A-
          </button>
          <span aria-live="polite" style={{ fontSize: '0.85rem', fontWeight: 600, minWidth: '42px', textAlign: 'center' }}>
            {preferences.font_size}px
          </span>
          <button
            className="btn btn-secondary"
            style={{ padding: '6px 12px' }}
            onClick={() => updatePreference('font_size', Math.min(FONT_MAX, preferences.font_size + 1))}
            disabled={preferences.font_size >= FONT_MAX}
            aria-label="A+ Mărește fontul"
          >
            A+
          </button>
        </div>

        <button
          className={`btn ${preferences.reading_ruler_enabled ? 'btn-primary' : 'btn-secondary'}`}
          style={{ padding: '6px 14px' }}
          onClick={() => updatePreference('reading_ruler_enabled', !preferences.reading_ruler_enabled)}
          aria-pressed={preferences.reading_ruler_enabled}
          title="Rigla de citire te ajută să nu sari rânduri"
        >
          📏 Riglă {preferences.reading_ruler_enabled ? 'Activă' : 'Oprită'}
        </button>

        <button
          className={`btn ${preferences.syllable_highlight ? 'btn-primary' : 'btn-secondary'}`}
          style={{ padding: '6px 14px' }}
          onClick={() => updatePreference('syllable_highlight', !preferences.syllable_highlight)}
          aria-pressed={preferences.syllable_highlight}
          title="Colorează silabele alternativ în textele lecțiilor"
        >
          🔡 Silabe {preferences.syllable_highlight ? 'Colorate' : 'Oprite'}
        </button>

        <button
          className="btn btn-soft"
          style={{ padding: '6px 14px' }}
          onClick={() => setIsOpen(!isOpen)}
          aria-expanded={isOpen}
          aria-controls="accessibility-panel"
        >
          ⚙️ Culori, Font & Spațiere
        </button>
      </div>

      {isOpen && (
        <div
          id="accessibility-panel"
          style={{
            width: '100%', marginTop: '12px', paddingTop: '12px', borderTop: '1px solid var(--border-color)',
            display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: '14px',
          }}
        >
          <div>
            <label htmlFor="pref-theme" style={labelStyle}>🎨 Paletă pastel</label>
            <select id="pref-theme" value={preferences.color_theme} style={fieldStyle}
              onChange={(e) => updatePreference('color_theme', e.target.value)}>
              <option value="pastel-cream">🌾 Crem Cald (Odihnitor)</option>
              <option value="pastel-mint">🌿 Verde Mentă (Clar)</option>
              <option value="pastel-peach">🍑 Piersică Pal (Cald)</option>
              <option value="pastel-sky">☁️ Albastru Cer (Liniștit)</option>
              <option value="pastel-dark">🌙 Mod Noapte Odihnitor</option>
            </select>
          </div>

          <div>
            <label htmlFor="pref-font" style={labelStyle}>🔤 Font prietenos cu dislexia</label>
            <select id="pref-font" value={preferences.font_family} style={fieldStyle}
              onChange={(e) => updatePreference('font_family', e.target.value)}>
              <option value="Lexend">Lexend (Recomandat)</option>
              <option value="Atkinson">Atkinson Hyperlegible</option>
              <option value="OpenDyslexic">OpenDyslexic</option>
              <option value="System">Standard Sistem</option>
            </select>
          </div>

          <div>
            <label htmlFor="pref-letter-spacing" style={labelStyle}>
              ↔️ Spațiere între litere: {preferences.letter_spacing.toFixed(2)} em
            </label>
            <input id="pref-letter-spacing" type="range" min="0" max="0.3" step="0.01" style={{ width: '100%', minHeight: '44px' }}
              value={preferences.letter_spacing}
              onChange={(e) => updatePreference('letter_spacing', parseFloat(e.target.value))} />
          </div>

          <div>
            <label htmlFor="pref-line-height" style={labelStyle}>
              ↕️ Spațiere între rânduri: {preferences.line_height.toFixed(2)}
            </label>
            <input id="pref-line-height" type="range" min="1.2" max="2.5" step="0.05" style={{ width: '100%', minHeight: '44px' }}
              value={preferences.line_height}
              onChange={(e) => updatePreference('line_height', parseFloat(e.target.value))} />
          </div>

          <div>
            <label htmlFor="pref-tts" style={labelStyle}>🔊 Viteză citire audio</label>
            <select id="pref-tts" value={String(preferences.tts_speed)} style={fieldStyle}
              onChange={(e) => updatePreference('tts_speed', parseFloat(e.target.value))}>
              <option value="0.5">Foarte lent (0.5x)</option>
              <option value="0.75">Lent (0.75x)</option>
              <option value="0.9">Optim Dislexie (0.9x)</option>
              <option value="1">Normal (1.0x)</option>
              <option value="1.25">Rapid (1.25x)</option>
            </select>
          </div>

          <div>
            <label htmlFor="pref-extra-time" style={labelStyle}>⏱️ Timp suplimentar la examen (CES)</label>
            <select id="pref-extra-time" value={preferences.extra_time_minutes} style={fieldStyle}
              disabled={examMode}
              aria-describedby="pref-extra-time-help"
              onChange={(e) => updatePreference('extra_time_minutes', parseInt(e.target.value, 10))}>
              {[0, 15, 30, 45, 60].map((m) => (
                <option key={m} value={m}>{m === 0 ? 'Fără timp suplimentar' : `+${m} minute`}</option>
              ))}
            </select>
            <small id="pref-extra-time-help" style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>
              {examMode ? 'Nu se poate schimba în timpul simulării.' : 'Maximum 60 de minute, conform metodologiei CES.'}
            </small>
          </div>

          <div>
            <label htmlFor="pref-ruler-height" style={labelStyle}>📏 Înălțimea riglei: {preferences.ruler_height}px</label>
            <input id="pref-ruler-height" type="range" min="24" max="120" step="4" style={{ width: '100%', minHeight: '44px' }}
              value={preferences.ruler_height}
              onChange={(e) => updatePreference('ruler_height', parseInt(e.target.value, 10))} />
          </div>

          <div>
            <label htmlFor="pref-ruler-tint" style={labelStyle}>🖍️ Culoarea riglei</label>
            <select id="pref-ruler-tint" value={preferences.ruler_tint} style={fieldStyle}
              onChange={(e) => updatePreference('ruler_tint', e.target.value)}>
              <option value="yellow">Galben</option>
              <option value="blue">Albastru</option>
              <option value="green">Verde</option>
              <option value="rose">Roz</option>
            </select>
          </div>

          <div style={{ gridColumn: '1 / -1', display: 'flex', justifyContent: 'flex-end' }}>
            <button type="button" className="btn btn-secondary" style={{ padding: '6px 12px', fontSize: '0.85rem' }}
              onClick={resetPreferences}>
              ↺ Resetează preferințele
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
