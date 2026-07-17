import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import clsx from 'clsx';
import { motion, AnimatePresence } from 'framer-motion';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../utils/api';
import styles from './Dashboard.module.css';

const Dashboard = () => {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [newProjectName, setNewProjectName] = useState('');
  const [newProjectDesc, setNewProjectDesc] = useState('');

  const { data: projects, isLoading, error } = useQuery({
    queryKey: ['projects'],
    queryFn: async () => {
      const response = await api.get('/projects');
      return response.data;
    }
  });

  const createProjectMutation = useMutation({
    mutationFn: async (newProject) => {
      const response = await api.post('/projects/', newProject);
      return response.data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      setIsModalOpen(false);
      setNewProjectName('');
      setNewProjectDesc('');
      navigate(`/projects/${data.id}`);
    }
  });

  const handleCreateProject = (e) => {
    e.preventDefault();
    if (!newProjectName.trim()) return;
    createProjectMutation.mutate({
      name: newProjectName,
      description: newProjectDesc
    });
  };

  return (
    <div className={styles.dashboard}>
      <header className={styles.header}>
        <h1 className={styles.title}>Projects</h1>
        <button className={styles.newProjectBtn} onClick={() => setIsModalOpen(true)}>
          <i className="bi bi-plus-lg"></i>
          New Project
        </button>
      </header>

      {isLoading ? (
        <div className="text-gray-400 p-8 text-center">Loading projects...</div>
      ) : error ? (
        <div className="text-red-400 p-8 text-center">Failed to load projects.</div>
      ) : !projects || projects.length === 0 ? (
        <div className="text-gray-400 p-8 text-center">No projects found. Create one to get started!</div>
      ) : (
        <div className={styles.projectsGrid}>
          {projects?.map((project, idx) => (
            <motion.div 
              key={project.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.05 }}
              className={clsx(styles.projectCard, "glass-panel")}
              onClick={() => navigate(`/projects/${project.id}`)}
            >
              <div className={styles.projectHeader}>
                <h3 className={styles.projectName}>{project.name}</h3>
                <span className={styles.projectStatus}>{project.status}</span>
              </div>
              <p className={styles.projectDesc}>{project.description || 'No description provided.'}</p>
              <div className={styles.projectFooter}>
                <span><i className="bi bi-clock"></i> Active</span>
                <i className="bi bi-arrow-right"></i>
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {/* New Project Modal */}
      <AnimatePresence>
        {isModalOpen && (
          <div className={styles.createModalOverlay}>
            <motion.div 
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className={styles.createModalContent}
            >
              <h2 className={styles.modalTitle}>
                <i className="bi bi-rocket-takeoff"></i>
                Create New Project
              </h2>
              <form onSubmit={handleCreateProject}>
                <div className={styles.formInputGroup}>
                  <label>Project Name</label>
                  <input 
                    type="text" 
                    required
                    value={newProjectName}
                    onChange={(e) => setNewProjectName(e.target.value)}
                    className={styles.formInput}
                    placeholder="e.g. E-commerce Backend"
                  />
                </div>
                <div className={styles.formInputGroup}>
                  <label>High-Level Goal / Description</label>
                  <textarea 
                    value={newProjectDesc}
                    onChange={(e) => setNewProjectDesc(e.target.value)}
                    className={styles.formTextarea}
                    placeholder="Describe what you want the AI agents to build..."
                  />
                </div>
                <div className={styles.modalActions}>
                  <button 
                    type="button"
                    onClick={() => setIsModalOpen(false)}
                    className={styles.modalBtnSecondary}
                  >
                    Cancel
                  </button>
                  <button 
                    type="submit"
                    disabled={createProjectMutation.isPending}
                    className={styles.modalBtnPrimary}
                  >
                    {createProjectMutation.isPending ? 'Creating...' : 'Create & Analyze'}
                  </button>
                </div>
              </form>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default Dashboard;
