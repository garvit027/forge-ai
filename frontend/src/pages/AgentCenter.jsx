import React, { useState } from 'react';
import clsx from 'clsx';
import { motion, AnimatePresence } from 'framer-motion';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../utils/api';
import styles from './AgentCenter.module.css';

const AgentCenter = () => {
  const workspaceId = localStorage.getItem('current_workspace_id');
  const queryClient = useQueryClient();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [newAgent, setNewAgent] = useState({ name: '', role: 'Executor', capabilities: '' });

  const { data: agents, isLoading, error } = useQuery({
    queryKey: ['agents', workspaceId],
    queryFn: async () => {
      const response = await api.get(`/workspaces/${workspaceId}/agents`);
      return response.data;
    },
    enabled: !!workspaceId,
  });

  const createAgentMutation = useMutation({
    mutationFn: async (agentData) => {
      const payload = {
        ...agentData,
        capabilities: agentData.capabilities.split(',').map(c => c.trim())
      };
      const response = await api.post(`/workspaces/${workspaceId}/agents`, payload);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents', workspaceId] });
      setIsModalOpen(false);
      setNewAgent({ name: '', role: 'Executor', capabilities: '' });
    }
  });

  const handleCreateAgent = (e) => {
    e.preventDefault();
    createAgentMutation.mutate(newAgent);
  };

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <h1 className={styles.title}>Agent Center</h1>
        <button className={styles.deployBtn} onClick={() => setIsModalOpen(true)}>
          <i className="bi bi-robot"></i>
          Deploy Agent
        </button>
      </header>
      
      <div className={styles.statsRow}>
        <div className={clsx(styles.statCard, "glass-panel")}>
          <div className={styles.statLabel}>Active Agents</div>
          <div className={styles.statValue}>{agents ? agents.length : 0}</div>
        </div>
        <div className={clsx(styles.statCard, "glass-panel")}>
          <div className={styles.statLabel}>Total Tasks Processed</div>
          <div className={styles.statValue}>
            {agents ? agents.reduce((sum, agent) => sum + agent.tasks, 0) : 0}
          </div>
        </div>
        <div className={clsx(styles.statCard, "glass-panel")}>
          <div className={styles.statLabel}>Cluster Health</div>
          <div className={styles.statValue} style={{color: 'var(--success)'}}>100%</div>
        </div>
      </div>

      <h2 className={styles.sectionTitle}>Agent Swarm</h2>
      
      {isLoading ? (
        <div className="text-gray-400 p-8 text-center">Loading agents...</div>
      ) : error ? (
        <div className="text-red-400 p-8 text-center">Failed to load agents.</div>
      ) : !agents || agents.length === 0 ? (
        <div className="text-gray-400 p-8 text-center">No agents found for this workspace.</div>
      ) : (
        <div className={styles.grid}>
          {agents?.map((agent, idx) => (
            <motion.div 
              key={agent.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.05 }}
              className={clsx(styles.card, "glass-panel")}
            >
              <div className={styles.cardHeader}>
                <div className={styles.avatar}>
                  <i className="bi bi-cpu"></i>
                </div>
                <div className={styles.info}>
                  <h3>{agent.name}</h3>
                  <span className={styles.type}>{agent.type}</span>
                </div>
                <div className={clsx(styles.statusIndicator, styles[agent.status])}></div>
              </div>
              
              <div className={styles.metrics}>
                <div className={styles.metric}>
                  <span>Tasks Processed</span>
                  <strong>{agent.tasks}</strong>
                </div>
                <div className={styles.metric}>
                  <span>Uptime</span>
                  <strong>{agent.uptime}</strong>
                </div>
              </div>
              
              <div className={styles.actions}>
                <button className={styles.actionBtn}>Configure</button>
                <button className={styles.actionBtn}>Logs</button>
              </div>
            </motion.div>
          ))}
        </div>
      )}

      <AnimatePresence>
        {isModalOpen && (
          <motion.div 
            className={styles.modalOverlay}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <motion.div 
              className={styles.modalContent}
              initial={{ scale: 0.95, y: 20 }}
              animate={{ scale: 1, y: 0 }}
              exit={{ scale: 0.95, y: 20 }}
            >
              <h2>Deploy New Agent</h2>
              <form onSubmit={handleCreateAgent} style={{display: 'flex', flexDirection: 'column', gap: '1.5rem'}}>
                <div className={styles.formGroup}>
                  <label>Agent Name</label>
                  <input 
                    type="text" 
                    required
                    placeholder="e.g. Senior QA Engineer"
                    className={styles.inputField}
                    value={newAgent.name}
                    onChange={(e) => setNewAgent({...newAgent, name: e.target.value})}
                  />
                </div>
                <div className={styles.formGroup}>
                  <label>Role</label>
                  <select 
                    className={styles.selectField}
                    value={newAgent.role}
                    onChange={(e) => setNewAgent({...newAgent, role: e.target.value})}
                  >
                    <option value="Planner">Planner</option>
                    <option value="Executor">Executor</option>
                    <option value="Validator">Validator</option>
                  </select>
                </div>
                <div className={styles.formGroup}>
                  <label>Capabilities (comma separated)</label>
                  <input 
                    type="text" 
                    placeholder="e.g. testing, python, review"
                    className={styles.inputField}
                    value={newAgent.capabilities}
                    onChange={(e) => setNewAgent({...newAgent, capabilities: e.target.value})}
                  />
                </div>
                <div className={styles.modalActions}>
                  <button type="button" className={styles.cancelBtn} onClick={() => setIsModalOpen(false)}>Cancel</button>
                  <button type="submit" className={styles.submitBtn} disabled={createAgentMutation.isPending}>
                    {createAgentMutation.isPending ? 'Deploying...' : 'Deploy'}
                  </button>
                </div>
              </form>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default AgentCenter;
