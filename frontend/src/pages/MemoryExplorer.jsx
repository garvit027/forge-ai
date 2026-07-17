import React, { useState } from 'react';
import clsx from 'clsx';
import { motion } from 'framer-motion';
import { useQuery } from '@tanstack/react-query';
import api from '../utils/api';
import styles from './MemoryExplorer.module.css';

const MemoryExplorer = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [filterType, setFilterType] = useState('All');
  const workspaceId = localStorage.getItem('current_workspace_id');

  const { data: memories, isLoading, error } = useQuery({
    queryKey: ['memory', workspaceId, searchQuery, filterType],
    queryFn: async () => {
      const response = await api.get(`/workspaces/${workspaceId}/memory`, {
        params: { search: searchQuery, filter_type: filterType }
      });
      return response.data;
    },
    enabled: !!workspaceId,
  });

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <div>
          <h1 className={styles.title}>Memory Explorer</h1>
          <p className={styles.subtitle}>Search through the vector database and agent short-term memory.</p>
        </div>
        <div className={styles.storageInfo}>
          <i className="bi bi-database"></i>
          <span>1.2 MB / 500 MB</span>
        </div>
      </header>

      <div className={styles.searchSection}>
        <div className={styles.searchBar}>
          <i className="bi bi-search"></i>
          <input 
            type="text" 
            placeholder="Search for context, code snippets, or decisions..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
        </div>
        <div className={styles.filters}>
          {['All', 'Code', 'Decisions', 'Context'].map(f => (
            <button 
              key={f}
              className={clsx(styles.filterBtn, filterType === f && styles.active)}
              onClick={() => setFilterType(f)}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      {isLoading ? (
        <div className="text-gray-400 p-8 text-center">Loading memories...</div>
      ) : error ? (
        <div className="text-red-400 p-8 text-center">Failed to load memories.</div>
      ) : !memories || memories.length === 0 ? (
        <div className="text-gray-400 p-8 text-center">No memories found for this query.</div>
      ) : (
        <div className={styles.resultsGrid}>
          {memories?.map((memory, idx) => (
            <motion.div 
              key={memory.id}
              initial={{ opacity: 0, scale: 0.98 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: idx * 0.1 }}
              className={clsx(styles.memoryCard, "glass-panel")}
            >
              <div className={styles.cardHeader}>
                <span className={styles.memoryType}>
                  <i className="bi bi-file-earmark-text"></i>
                  {memory.type}
                </span>
                <span className={styles.relevance}>
                  {Math.round(memory.relevance * 100)}% Match
                </span>
              </div>
              <p className={styles.content}>{memory.content}</p>
              <div className={styles.cardFooter}>
                <span><i className="bi bi-clock"></i> {memory.timestamp}</span>
                <button className={styles.inspectBtn}>Inspect</button>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
};

export default MemoryExplorer;
