import React, { useState, useEffect, useRef } from 'react';
import clsx from 'clsx';
import styles from './LiveLogTerminal.module.css';

const LiveLogTerminal = ({ logs = [] }) => {
  const logEndRef = useRef(null);

  // Auto-scroll to bottom
  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  return (
    <div className={styles.terminalContainer}>
      <div className={styles.header}>
        <div className={clsx(styles.dot, styles.red)}></div>
        <div className={clsx(styles.dot, styles.yellow)}></div>
        <div className={clsx(styles.dot, styles.green)}></div>
      </div>
      <div className={styles.logArea}>
        {logs.map((log) => (
          <div key={log.id} className={styles.logLine}>
            <span className={styles.timestamp}>[{log.timestamp}]</span>
            <span className={clsx(styles.source, styles[log.source])}>[{log.source}]</span>
            <span className={styles.message}>{log.message}</span>
          </div>
        ))}
        <div ref={logEndRef} />
      </div>
    </div>
  );
};

export default LiveLogTerminal;
