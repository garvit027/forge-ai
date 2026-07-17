import React from 'react';
import clsx from 'clsx';
import { motion } from 'framer-motion';
import { useQuery } from '@tanstack/react-query';
import api from '../utils/api';
import styles from './Analytics.module.css';

const Analytics = () => {
  const workspaceId = localStorage.getItem('current_workspace_id');

  const { data: analytics, isLoading, error } = useQuery({
    queryKey: ['analytics', workspaceId],
    queryFn: async () => {
      const response = await api.get(`/workspaces/${workspaceId}/analytics`);
      return response.data;
    },
    enabled: !!workspaceId,
  });

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <h1 className={styles.title}>System Analytics</h1>
        <div className={styles.timeRange}>
          <button className={styles.rangeBtn}>24h</button>
          <button className={clsx(styles.rangeBtn, styles.active)}>7d</button>
          <button className={styles.rangeBtn}>30d</button>
        </div>
      </header>

      {isLoading ? (
        <div className="text-gray-400 p-8 text-center">Loading analytics...</div>
      ) : error ? (
        <div className="text-red-400 p-8 text-center">Failed to load analytics.</div>
      ) : (
        <div className={styles.kpiGrid}>
          <div className={clsx(styles.kpiCard, "glass-panel")}>
            <div className={styles.kpiLabel}>Total Tokens Used</div>
            <div className={styles.kpiValue}>
              {analytics?.totalTokensUsed > 1000 ? `${(analytics.totalTokensUsed / 1000).toFixed(1)}k` : analytics?.totalTokensUsed || 0}
            </div>
            <div className={styles.kpiTrend} style={{color: 'var(--success)'}}>
              <i className="bi bi-arrow-up-right"></i> Current Workspace
            </div>
          </div>
          <div className={clsx(styles.kpiCard, "glass-panel")}>
            <div className={styles.kpiLabel}>Tasks Completed</div>
            <div className={styles.kpiValue}>{analytics?.completedTasks || 0}</div>
            <div className={styles.kpiTrend} style={{color: 'var(--success)'}}>
              <i className="bi bi-check-circle"></i> out of {analytics?.totalTasks || 0} total tasks
            </div>
          </div>
          <div className={clsx(styles.kpiCard, "glass-panel")}>
            <div className={styles.kpiLabel}>Cluster Health</div>
            <div className={styles.kpiValue}>{analytics?.clusterHealth || 100}%</div>
            <div className={styles.kpiTrend} style={{color: analytics?.clusterHealth < 100 ? 'var(--warning)' : 'var(--success)'}}>
              <i className="bi bi-heart-pulse"></i> Success rate
            </div>
          </div>
        </div>
      )}

      <div className={styles.chartsGrid}>
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className={clsx(styles.chartCard, "glass-panel")}
        >
          <h3 className={styles.chartTitle}>Token Usage Over Time</h3>
          <div className={styles.mockChart}>
            <div className={styles.barContainer}>
              <div className={styles.bar} style={{height: '40%'}}></div>
              <span>Mon</span>
            </div>
            <div className={styles.barContainer}>
              <div className={styles.bar} style={{height: '65%'}}></div>
              <span>Tue</span>
            </div>
            <div className={styles.barContainer}>
              <div className={styles.bar} style={{height: '50%'}}></div>
              <span>Wed</span>
            </div>
            <div className={styles.barContainer}>
              <div className={styles.bar} style={{height: '80%'}}></div>
              <span>Thu</span>
            </div>
            <div className={styles.barContainer}>
              <div className={styles.bar} style={{height: '100%'}}></div>
              <span>Fri</span>
            </div>
            <div className={styles.barContainer}>
              <div className={styles.bar} style={{height: '30%'}}></div>
              <span>Sat</span>
            </div>
            <div className={styles.barContainer}>
              <div className={styles.bar} style={{height: '25%'}}></div>
              <span>Sun</span>
            </div>
          </div>
        </motion.div>

        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className={clsx(styles.chartCard, "glass-panel")}
        >
          <h3 className={styles.chartTitle}>Task Distribution</h3>
          <div className={styles.mockPie}>
            <div className={styles.legend}>
              <div className={styles.legendItem}>
                <span className={styles.dot} style={{background: 'var(--accent-primary)'}}></span>
                Backend API (45%)
              </div>
              <div className={styles.legendItem}>
                <span className={styles.dot} style={{background: 'var(--success)'}}></span>
                Database Migrations (30%)
              </div>
              <div className={styles.legendItem}>
                <span className={styles.dot} style={{background: 'var(--warning)'}}></span>
                UI Components (25%)
              </div>
            </div>
            <div className={styles.pieCircle}>
              <i className="bi bi-pie-chart-fill"></i>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default Analytics;
