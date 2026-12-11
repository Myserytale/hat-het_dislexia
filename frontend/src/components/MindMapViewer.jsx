import React, { useState } from 'react';
import AudioPlayer from './AudioPlayer';
import './MindMapViewer.css';

export default function MindMapViewer({ scheme }) {

  const [selectedNodeId, setSelectedNodeId] = useState(null);
  const [collapsedNodes, setCollapsedNodes] = useState(new Set());

  if (!scheme?.nodes?.length) {
    return null;
  }

  const nodes = scheme.nodes;
  const edges = scheme.edges || [];

  const nodeMap = new Map(
    nodes.map(node => [node.id, node])
  );

  const root = nodeMap.get('root');

  if (!root) {
    return <p>Harta nu poate fi afișată.</p>;
  }

  const selectedNode = nodeMap.get(selectedNodeId);


  // Find the children of a node
  const getChildren = (nodeId) => {

    return edges
      .filter(edge => edge.from_node === nodeId)
      .map(edge => ({
        node: nodeMap.get(edge.to_node),
        relation: edge.relation
      }))
      .filter(child => child.node);

  };


  // Expand or collapse a branch
  const toggleBranch = (nodeId) => {

    setCollapsedNodes(previous => {

      const next = new Set(previous);

      if (next.has(nodeId)) {
        next.delete(nodeId);
      } else {
        next.add(nodeId);
      }

      return next;

    });

  };


  // Expand all branches
  const expandAll = () => {

    setCollapsedNodes(new Set());

  };


  // Collapse all branches
  const collapseAll = () => {

    setCollapsedNodes(
      new Set(edges.map(edge => edge.from_node))
    );

  };


  // Generate audio description
  const audioText = [
    scheme.title,

    ...nodes.map(node =>
      `${node.label}. ${node.description}`
    ),

    ...edges.map(edge => {

      const from = nodeMap.get(edge.from_node);
      const to = nodeMap.get(edge.to_node);

      return `${from?.label || ''} ${edge.relation} ${to?.label || ''}.`;

    })

  ].join('. ');


  // Calculate the required width based on labels and branches
    const getBranchWeight = (nodeId) => {

    const node = nodeMap.get(nodeId);

    if (!node) {
        return 1;
    }

    const longestWord = Math.max(
        1,
        ...node.label.split(/\s+/).map(word => word.length)
    );

    const labelWeight = Math.max(
        1,
        longestWord / 7
    );

    if (collapsedNodes.has(nodeId)) {
        return labelWeight;
    }

    const children = getChildren(nodeId);

    if (children.length === 0) {
        return labelWeight;
    }

    const childrenWeight = children.reduce(
        (total, child) =>
        total + getBranchWeight(child.node.id),
        0
    );

    return Math.max(
        labelWeight,
        childrenWeight
    );
    };


  // Recursive tree rendering
  const renderNode = (node, relation = null, isRoot = false) => {

    const children = getChildren(node.id);

    const isCollapsed = collapsedNodes.has(node.id);

    const isSelected = selectedNodeId === node.id;

    return (

      <li
        key={node.id}
        className="ai-mindmap-item"
        style={{
          flexGrow: getBranchWeight(node.id)
        }}
      >

        {/* Relation to parent */}

        {relation && (

          <span className="ai-mindmap-relation">

            {relation}

          </span>

        )}


        {/* Concept node */}

        <div className="ai-mindmap-node-wrapper">

          <button
            type="button"
            className={`
              ai-mindmap-node
              ${isRoot ? 'ai-mindmap-root' : ''}
              ${isSelected ? 'ai-mindmap-selected' : ''}
            `}
            style={{
              backgroundColor: node.color
            }}
            aria-pressed={isSelected}
            aria-label={`Vezi explicația pentru ${node.label}`}
            onClick={() => {

              setSelectedNodeId(
                isSelected ? null : node.id
              );

            }}
          >

            {node.label}

          </button>


          {/* Expand / collapse button */}

          {children.length > 0 && (

            <button
              type="button"
              className="ai-mindmap-toggle"
              aria-expanded={!isCollapsed}
              aria-label={
                isCollapsed
                  ? `Extinde ramura ${node.label}`
                  : `Restrânge ramura ${node.label}`
              }
              onClick={() => toggleBranch(node.id)}
            >

              {isCollapsed ? '+' : '−'}

            </button>

          )}

        </div>


        {/* Children */}

        {children.length > 0 && !isCollapsed && (

          <ul className="ai-mindmap-children">

            {children.map(child =>

              renderNode(
                child.node,
                child.relation
              )

            )}

          </ul>

        )}

      </li>

    );

  };


  return (

    <section
      className="ai-mindmap-container"
      aria-label="Harta interactivă a ideilor"
    >

      {/* Header */}

      <div className="ai-mindmap-header">

        <h3>{scheme.title}</h3>

        <AudioPlayer
          text={audioText}
          label="Ascultă harta"
        />

      </div>


      <p className="ai-mindmap-instructions">

        Selectează un concept pentru a vedea explicația.
        Folosește butoanele + și − pentru a explora ramurile.

      </p>


      {/* Controls */}

      <div className="ai-mindmap-controls">

        <button
          type="button"
          className="btn btn-secondary"
          onClick={expandAll}
        >

          Extinde tot

        </button>

        <button
          type="button"
          className="btn btn-secondary"
          onClick={collapseAll}
        >

          Restrânge tot

        </button>

      </div>


      {/* Conceptual tree */}

      <div className="ai-mindmap-scroll">

        <ul className="ai-mindmap-tree">

          {renderNode(root, null, true)}

        </ul>

      </div>


      {/* Selected node explanation */}

      {selectedNode && (

        <div
          className="ai-mindmap-description"
          role="region"
          aria-label="Explicația conceptului"
          aria-live="polite"
        >

          <div className="ai-mindmap-description-header">

            <h4>{selectedNode.label}</h4>

            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setSelectedNodeId(null)}
            >

              Închide

            </button>

          </div>

          <p>{selectedNode.description}</p>

          <AudioPlayer
            text={`${selectedNode.label}. ${selectedNode.description}`}
            label="Ascultă explicația"
          />

        </div>

      )}

    </section>

  );

}