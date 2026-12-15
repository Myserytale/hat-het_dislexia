import React from 'react';

const TABS = [
  ['home', '🏠 Acasă'],
  ['learning', '📘 Învățare'],
  ['exam', '🎓 Examen'],
  ['results', '📈 Rezultatele mele'],
];

// Leaving a running simulation is safe: answers and remaining time are auto-saved and resumable.
export default function Header({ activeTab, setActiveTab }) {
  const go = setActiveTab;

  return (
    <header className="no-print" style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      flexWrap: 'wrap',
      gap: '16px',
      marginBottom: '20px',
      paddingBottom: '16px',
      borderBottom: '2px solid var(--border-color)'
    }}>
      <button
        type="button"
        onClick={() => go('home')}
        aria-label="Hát-Hét Dislexia — pagina principală"
        style={{
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          gap: '10px',
          background: 'none',
          border: 'none',
          padding: 0,
          textAlign: 'left',
          fontFamily: 'inherit'
        }}
      >
        <span style={{ fontSize: '2rem' }} aria-hidden="true">📖</span>
        <div>
          <h1 style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--text-main)', margin: 0 }}>
            Hát-Hét Dislexia
          </h1>
          <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', margin: 0 }}>
            Evaluarea Națională • Limba și Literatura Română
          </p>
        </div>
      </button>

      <nav aria-label="Navigare principală" style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
        {TABS.map(([tab, label]) => (
          <button
            key={tab}
            type="button"
            className={`btn ${activeTab === tab ? 'btn-primary' : 'btn-secondary'}`}
            aria-current={activeTab === tab ? 'page' : undefined}
            onClick={() => go(tab)}
          >
            {label}
          </button>
        ))}
      </nav>
    </header>
  );
}
