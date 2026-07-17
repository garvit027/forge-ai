import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import api from '../../utils/api';
import clsx from 'clsx';
import styles from './CodeExplorer.module.css';

const CodeExplorer = ({ projectId }) => {
  const [files, setFiles] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);
  const [fileContent, setFileContent] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const fetchFiles = async () => {
    setIsRefreshing(true);
    try {
      const response = await api.get(`/projects/${projectId}/files`);
      setFiles(response.data.files || []);
    } catch (err) {
      console.error('Failed to fetch workspace files:', err);
    } finally {
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    fetchFiles();
  }, [projectId]);

  const handleFileClick = async (file) => {
    if (file.type === 'directory') return; // Do nothing for directories yet
    
    setSelectedFile(file);
    setIsLoading(true);
    setFileContent('');
    
    try {
      const response = await api.get(`/projects/${projectId}/files/content`, {
        params: { path: file.path }
      });
      setFileContent(response.data.content || '');
    } catch (err) {
      setFileContent('Error loading file content.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.sidebar}>
        <div className={styles.sidebarHeader}>
          <h3>Workspace Files</h3>
          <button 
            className={styles.refreshBtn} 
            onClick={fetchFiles}
            disabled={isRefreshing}
          >
            <i className={clsx("bi bi-arrow-clockwise", { "spin": isRefreshing })}></i>
          </button>
        </div>
        <div className={styles.fileList}>
          {files.length === 0 && (
            <p className="text-gray-500 text-sm p-4">No files generated yet.</p>
          )}
          {files.map((file, idx) => (
            <div 
              key={idx} 
              className={clsx(styles.fileItem, {
                [styles.selected]: selectedFile?.path === file.path,
                [styles.directory]: file.type === 'directory'
              })}
              onClick={() => handleFileClick(file)}
            >
              <i className={clsx("bi", file.type === 'directory' ? 'bi-folder2 text-blue-400' : 'bi-file-earmark-code text-gray-300')}></i>
              <span>{file.name}</span>
            </div>
          ))}
        </div>
      </div>
      <div className={styles.editor}>
        {selectedFile ? (
          <>
            <div className={styles.editorHeader}>
              <i className="bi bi-file-earmark-code"></i>
              <span>{selectedFile.path}</span>
            </div>
            <div className={styles.editorContent}>
              {isLoading ? (
                <div className="flex items-center justify-center h-full text-gray-500">
                  <div className="spinner-border text-primary" role="status"></div>
                </div>
              ) : (
                <pre><code>{fileContent}</code></pre>
              )}
            </div>
          </>
        ) : (
          <div className={styles.emptyEditor}>
            <i className="bi bi-code-slash text-4xl mb-4 text-gray-600"></i>
            <p className="text-gray-500">Select a file to view its contents.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default CodeExplorer;
