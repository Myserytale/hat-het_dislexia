import React from 'react';
import AudioPlayer from './AudioPlayer';
import { expandNounCases } from '../utils/textFormatters';

export default function SchemaViewer({ scheme }) {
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

      {/* Nodes visual grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '12px' }}>
        {scheme.nodes.map((node) => (
          <div
            key={node.id}
            style={{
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
          </div>
        ))}
      </div>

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
