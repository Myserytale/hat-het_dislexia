import React, { useState, useEffect, useRef } from 'react';
import AudioPlayer from './AudioPlayer';
import { expandNounCases } from '../utils/textFormatters';
import { apiFetch } from '../utils/api';

const MAX_HISTORY_TURNS = 8;

// Conversation turns for the backend (oldest first, without the greeting).
export function buildHistory(messages) {
  return messages
    .slice(1)
    .filter((m) => m.text && !m.failed)
    .map((m) => ({ role: m.sender === 'user' ? 'user' : 'assistant', content: m.text.slice(0, 4000) }))
    .slice(-MAX_HISTORY_TURNS);
}

const speechFor = (m) => [m.text, ...(m.guidelines || []), m.encouragement].filter(Boolean).join('. ');

export default function AiTutorDrawer({ currentTopic, contextType = "lesson", contextId = null }) {
  const [isOpen, setIsOpen] = useState(false);
  const [inputMessage, setInputMessage] = useState('');
  const [messages, setMessages] = useState([
    {
      sender: 'ai',
      text: 'Salut! Sunt Lumi, asistentul tău de învățare. 🦉 Spune-mi ce concept nu îți este clar sau dacă ai nevoie de o schemă de idei pentru compunere!'
    }
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const [sessionId] = useState(() => crypto.randomUUID());

  useEffect(() => {
    if (isOpen && messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isLoading, isOpen]);

  const sendMessage = async (textToSend) => {
    const text = textToSend || inputMessage;
    if (!text.trim() || isLoading) return;

    const userMsg = { sender: 'user', text };
    const history = buildHistory(messages);
    setMessages(prev => [...prev, userMsg]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await apiFetch('/api/ai/chat', {
        method: 'POST',
        body: JSON.stringify({
          message: text,
          context_type: contextType,
          context_id: contextId,
          current_topic: currentTopic,
          session_id: sessionId,
          history
        })
      });

      if (!response.ok) throw new Error('Eroare asistent');

      const data = await response.json();
      setMessages(prev => [
        ...prev,
        {
          sender: 'ai',
          text: data.reply,
          guidelines: data.guiding_questions,
          encouragement: data.encouragement
        }
      ]);
    } catch (err) {
      setMessages(prev => [
        ...prev,
        {
          sender: 'ai',
          failed: true,
          text: 'Sunt aici alături de tine! Amintește-ți regula de bază: ia lucrurile pe rând, pas cu pas.'
        }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <>
      {!isOpen && (
        <button
          className="ai-floating-btn"
          onClick={() => setIsOpen(true)}
          title="Deschide asistentul AI Lumi pentru explicații suplimentare"
        >
          🦉 Asistent AI Lumi
        </button>
      )}

      {isOpen && (
        <div className="ai-drawer">
          <div className="ai-header">
            <span>🦉 Asistentul Lumi</span>
            <button
              onClick={() => setIsOpen(false)}
              aria-label="Închide asistentul AI Lumi"
              style={{ background: 'none', border: 'none', fontSize: '1.2rem', cursor: 'pointer', color: 'inherit' }}
            >
              ✕
            </button>
          </div>

          <div className="ai-body" role="log" aria-live="polite" aria-label="Conversația cu Lumi">
            {messages.map((m, idx) => (
              <div key={idx} className={`chat-bubble ${m.sender}`}>
                <div style={{ whiteSpace: 'pre-line' }}>{expandNounCases(m.text)}</div>
                {m.guidelines && m.guidelines.length > 0 && (
                  <div style={{ marginTop: '8px', fontSize: '0.85rem', opacity: 0.9 }}>
                    <strong>Întrebări ajutătoare:</strong>
                    <ul style={{ paddingLeft: '16px', marginTop: '4px' }}>
                      {m.guidelines.map((g, gi) => (
                        <li key={gi}>{g}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {m.encouragement && (
                  <div style={{ marginTop: '6px', fontStyle: 'italic', fontSize: '0.82rem', color: 'var(--success-text)' }}>
                    💡 {m.encouragement}
                  </div>
                )}
                {m.sender === 'ai' && (
                  <AudioPlayer text={speechFor(m)} label="Ascultă" />
                )}
              </div>
            ))}
            {isLoading && (
              <div className="chat-bubble ai">
                <em>Lumi se gândește la cea mai simplă explicație... ✨</em>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Quick suggestions */}
          <div style={{ padding: '8px 12px', background: 'var(--bg-primary)', display: 'flex', gap: '6px', overflowX: 'auto' }}>
            <button
              type="button"
              className="btn btn-secondary"
              style={{ fontSize: '0.75rem', padding: '4px 8px', whiteSpace: 'nowrap' }}
              onClick={() => sendMessage("Cum recunosc substantivul?")}
            >
              💡 Substantiv?
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              style={{ fontSize: '0.75rem', padding: '4px 8px', whiteSpace: 'nowrap' }}
              onClick={() => sendMessage("Cum recunosc cazurile substantivului?")}
            >
              🏷️ Cazuri?
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              style={{ fontSize: '0.75rem', padding: '4px 8px', whiteSpace: 'nowrap' }}
              onClick={() => sendMessage("Cum fac planul pentru compunere?")}
            >
              📝 Plan compunere?
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              style={{ fontSize: '0.75rem', padding: '4px 8px', whiteSpace: 'nowrap' }}
              onClick={() => sendMessage("Cum deosebesc diftongul de hiat?")}
            >
              🟡 Diftong vs Hiat?
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              style={{ fontSize: '0.75rem', padding: '4px 8px', whiteSpace: 'nowrap' }}
              onClick={() => sendMessage("Cum recunosc figurile de stil?")}
            >
              🎨 Figuri de stil?
            </button>
          </div>

          <form
            onSubmit={(e) => { e.preventDefault(); sendMessage(); }}
            style={{ padding: '12px', borderTop: '1px solid var(--border-color)', display: 'flex', gap: '8px' }}
          >
            <label htmlFor="lumi-input" className="sr-only">Întrebarea ta pentru Lumi</label>
            <input
              id="lumi-input"
              type="text"
              maxLength={2000}
              placeholder="Întreabă-l pe Lumi..."
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              style={{
                flex: 1,
                minWidth: 0,
                padding: '8px 12px',
                borderRadius: '8px',
                border: '1px solid var(--border-color)',
                background: 'var(--bg-card)',
                color: 'var(--text-main)',
                fontFamily: 'inherit'
              }}
            />
            <button
              type="submit"
              className="btn btn-primary"
              style={{ padding: '8px 14px', flexShrink: 0 }}
              disabled={isLoading || !inputMessage.trim()}
            >
              Trimite
            </button>
          </form>
        </div>
      )}
    </>
  );
}
