import React, { useState } from 'react';
import AudioPlayer from './AudioPlayer';
import { expandNounCases } from '../utils/textFormatters';

export default function SchemaViewer({ scheme }) {
  const [activeNodeId, setActiveNodeId] = useState(null);

  if (!scheme || !scheme.nodes || scheme.nodes.length === 0) {
    return null;
  }

  const getNodeDescription = (node) => {
    if (node.description) return expandNounCases(node.description);

    const descriptions = {
      'Grupuri de sunete': 'Sunete rostite împreună în aceeași silabă sau în silabe diferite',
      'Figuri de Stil': 'Procedee expresive care dau textului mai multă forță și emoție'
    };

    return descriptions[node.label] || '';
  };

  const nodeLabelsById = Object.fromEntries(
    scheme.nodes.map((node) => [node.id, expandNounCases(node.label)])
  );

  const activeNode = scheme.nodes.find((n) => n.id === activeNodeId);
  const activeRelations = activeNode
    ? (scheme.edges || [])
        .filter((e) => e.from_node === activeNode.id || e.to_node === activeNode.id)
        .map((e) => `${nodeLabelsById[e.from_node] || e.from_node} ${e.relation} ${nodeLabelsById[e.to_node] || e.to_node}`)
    : [];
  const activeNodeSpeech = activeNode
    ? [expandNounCases(activeNode.label), getNodeDescription(activeNode), ...activeRelations].filter(Boolean).join('. ')
    : '';

  const schemeAudioSummary = [
    scheme.title,
    ...scheme.nodes.map((node) => {
      const label = expandNounCases(node.label);
      const desc = getNodeDescription(node);
      return desc ? `${label}: ${desc}` : label;
    }),
  ].join('. ');

  return (
    <div style={{ marginTop: '16px', padding: '16px', backgroundColor: 'var(--bg-primary)', borderRadius: '16px', border: '1px solid var(--border-color)' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '8px', marginBottom: '12px' }}>
        <h4 style={{ fontSize: '1.05rem', display: 'flex', alignItems: 'center', gap: '8px', margin: 0 }}>
          🗺️ Schemă Vizuală: {scheme.title}
        </h4>
        <AudioPlayer text={schemeAudioSummary} label="Ascultă schema" />
      </div>

      <p style={{ margin: '0 0 10px', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
        Apasă pe o căsuță ca să vezi legăturile ei și să o asculți.
      </p>

      {/* Nodes visual grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '12px' }}>
        {scheme.nodes.map((node) => (
          <button
            type="button"
            key={node.id}
            className="schema-node"
            aria-pressed={activeNodeId === node.id}
            aria-controls="schema-node-details"
            onClick={() => setActiveNodeId(activeNodeId === node.id ? null : node.id)}
            style={{
              textAlign: 'left',
              font: 'inherit',
              cursor: 'pointer',
              minHeight: '48px',
              outline: activeNodeId === node.id ? '3px solid var(--primary-accent)' : undefined,
              outlineOffset: '2px',
              padding: '12px 14px',
              borderRadius: '12px',
              backgroundColor: node.color || '#FDE68A',
              color: '#1F2937',
              boxShadow: '0 2px 6px rgba(0,0,0,0.06)',
              border: '1px solid rgba(0,0,0,0.08)'
            }}
          >
            <strong style={{ display: 'block', fontSize: '0.95rem' }}>
              {expandNounCases(node.label)}
            </strong>
            {getNodeDescription(node) && (
              <span style={{ fontSize: '0.82rem', marginTop: '4px', display: 'block', opacity: 0.92, lineHeight: 1.55 }}>
                {getNodeDescription(node)}
              </span>
            )}
          </button>
        ))}
      </div>

      {activeNode && (
        <div
          id="schema-node-details"
          role="region"
          aria-live="polite"
          aria-label={`Detalii: ${expandNounCases(activeNode.label)}`}
          style={{ marginTop: '12px', padding: '12px 14px', borderRadius: '12px', background: 'var(--bg-card)', border: '1px solid var(--border-color)' }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
            <strong>{expandNounCases(activeNode.label)}</strong>
            <AudioPlayer text={activeNodeSpeech} label="Ascultă nodul" />
          </div>
          {getNodeDescription(activeNode) && <p style={{ margin: '6px 0' }}>{getNodeDescription(activeNode)}</p>}
          {activeRelations.length > 0 && (
            <ul style={{ margin: '6px 0 0', paddingLeft: '18px' }}>
              {activeRelations.map((r, i) => <li key={i}>{r}</li>)}
            </ul>
          )}
        </div>
      )}

      {/* Relations */}
      {scheme.edges && scheme.edges.length > 0 && (
        <div style={{ marginTop: '14px', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
          <strong>Legături cheie: </strong>
          {scheme.edges.map((edge, i) => {
            const fromLabel = nodeLabelsById[edge.from_node] || edge.from_node;
            const toLabel = nodeLabelsById[edge.to_node] || edge.to_node;
            return (
              <span key={i} style={{ display: 'inline-block', marginRight: '12px', background: 'var(--bg-card)', color: 'var(--text-main)', padding: '3px 10px', borderRadius: '6px', border: '1px solid var(--border-color)', marginTop: '4px' }}>
                <strong>{fromLabel}</strong> ➔ <em>{edge.relation}</em> ➔ <strong>{toLabel}</strong>
              </span>
            );
          })}
        </div>
      )}
    </div>
  );
}
