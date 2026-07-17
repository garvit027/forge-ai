import React, { useState, useEffect } from 'react';
import { 
  ReactFlow, 
  Background, 
  Controls, 
  Handle, 
  Position, 
  MarkerType 
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import styles from './ExecutionGraph.module.css';
import clsx from 'clsx';

// Custom Node for displaying Agent Tasks
const AgentNode = ({ data }) => {
  return (
    <div className={styles.agentNode}>
      <Handle type="target" position={Position.Top} />
      <div className={styles.agentNodeHeader}>
        <i className={`bi ${data.icon}`}></i>
        {data.label}
      </div>
      <div className={styles.agentNodeStatus}>
        <div className={clsx(styles.statusIndicator, styles[data.status])}></div>
        {data.taskName}
      </div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
};

const nodeTypes = {
  agent: AgentNode,
};

const ExecutionGraph = ({ nodes = [], edges = [] }) => {
  return (
    <div className={styles.graphContainer}>
      <ReactFlow 
        nodes={nodes} 
        edges={edges} 
        nodeTypes={nodeTypes}
        fitView
        colorMode="dark"
      >
        <Background color="var(--border-light)" gap={16} />
        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  );
};

export default ExecutionGraph;
