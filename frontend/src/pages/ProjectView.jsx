import React, { useState, useEffect } from 'react';
import { MarkerType } from '@xyflow/react';
import { useParams, useNavigate } from 'react-router-dom';
import clsx from 'clsx';
import { motion } from 'framer-motion';
import { useQuery } from '@tanstack/react-query';
import api from '../utils/api';
import styles from './ProjectView.module.css';
import ExecutionGraph from '../components/ui/ExecutionGraph';
import LiveLogTerminal from '../components/ui/LiveLogTerminal';
import CodeExplorer from '../components/ui/CodeExplorer';
import { useWebSocket } from '../hooks/useWebSocket';

const ProjectView = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  
  // WebSocket hook
  const { messages } = useWebSocket(id);

  // State for dynamic UI
  const [nodes, setNodes] = useState([]);
  const [edges, setEdges] = useState([]);
  const [logs, setLogs] = useState([]);

  // Process WebSocket Messages
  useEffect(() => {
    if (messages.length === 0) return;
    const latestMsg = messages[messages.length - 1];
    
    if (latestMsg.type === 'AGENT_SPAWNED') {
      const { node_id, agent_name, role, status } = latestMsg.payload;
      setNodes(prev => {
        if (prev.find(n => n.id === node_id)) return prev; // Avoid duplicates
        return [...prev, {
          id: node_id,
          type: 'agent',
          position: { x: 100 + (prev.length * 150), y: 50 + (prev.length % 2 * 100) }, // Simple auto-layout
          data: { 
            label: agent_name, 
            icon: role === 'Planner' ? 'bi-briefcase' : 'bi-server', 
            taskName: 'Initializing...', 
            status: status 
          }
        }];
      });
    }

    if (latestMsg.type === 'EDGE_CREATED') {
      const { source, target, label } = latestMsg.payload;
      setEdges(prev => [...prev, {
        id: `e-${source}-${target}`,
        source,
        target,
        animated: true,
        markerEnd: { type: MarkerType.ArrowClosed, color: 'var(--accent-primary)' },
        label
      }]);
    }

    if (latestMsg.type === 'AGENT_STATUS_CHANGED') {
      const { node_id, status } = latestMsg.payload;
      setNodes(prev => prev.map(n => 
        n.id === node_id ? { ...n, data: { ...n.data, status } } : n
      ));
    }

    if (latestMsg.type === 'LOG_EMITTED') {
      const { agent, message } = latestMsg.payload;
      setLogs(prev => [...prev, {
        id: prev.length + 1,
        timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
        source: agent,
        message
      }]);
    }
  }, [messages]);

  const { data: project, isLoading, error } = useQuery({
    queryKey: ['project', id],
    queryFn: async () => {
      const response = await api.get(`/projects/${id}`);
      return response.data;
    }
  });

  if (isLoading) return <div className="p-8 text-gray-400">Loading project details...</div>;
  if (error) return <div className="p-8 text-red-400">Failed to load project details.</div>;

  return (
    <div className={styles.projectView}>
      <header className={styles.header}>
        <h1 className={styles.title}>
          <button className={styles.backBtn} onClick={() => navigate(-1)}>
            <i className="bi bi-arrow-left"></i>
          </button>
          {project?.name}
        </h1>
        <span className={clsx("px-3 py-1 rounded-full text-xs font-medium bg-white/5 border border-white/10", {
            'text-yellow-400': project?.status === 'planning',
            'text-blue-400': project?.status === 'executing',
            'text-green-400': project?.status === 'completed'
        })}>
          {project?.status}
        </span>
      </header>

      <div className={styles.executionArea}>
        <motion.div 
          className={clsx(styles.panel, "glass-panel")}
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
        >
          <h3 className={styles.panelTitle}>
            <i className="bi bi-diagram-3"></i>
            Execution Graph
          </h3>
          <ExecutionGraph nodes={nodes} edges={edges} />
        </motion.div>

        <motion.div 
          className={clsx(styles.panel, "glass-panel")}
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
        >
          <h3 className={styles.panelTitle}>
            <i className="bi bi-terminal"></i>
            Live Agent Terminal
          </h3>
          <LiveLogTerminal logs={logs} />
        </motion.div>
      </div>
      
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="mt-6"
      >
        <h3 className={styles.panelTitle} style={{ marginBottom: '1rem' }}>
          <i className="bi bi-folder2-open"></i>
          Generated Source Code
        </h3>
        <CodeExplorer projectId={id} />
      </motion.div>
    </div>
  );
};

export default ProjectView;
