import React, { useState } from 'react';
import clsx from 'clsx';
import { motion } from 'framer-motion';
import useAuthStore from '../store/authStore';
import styles from './Settings.module.css';

const Settings = () => {
  const { user } = useAuthStore();
  const [activeTab, setActiveTab] = useState('profile');

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <h1 className={styles.title}>Settings</h1>
      </header>

      <div className={styles.layout}>
        <aside className={clsx(styles.sidebar, "glass-panel")}>
          <nav className={styles.nav}>
            <button 
              className={clsx(styles.navBtn, activeTab === 'profile' && styles.active)}
              onClick={() => setActiveTab('profile')}
            >
              <i className="bi bi-person"></i> Profile
            </button>
            <button 
              className={clsx(styles.navBtn, activeTab === 'organization' && styles.active)}
              onClick={() => setActiveTab('organization')}
            >
              <i className="bi bi-building"></i> Organization
            </button>
            <button 
              className={clsx(styles.navBtn, activeTab === 'api-keys' && styles.active)}
              onClick={() => setActiveTab('api-keys')}
            >
              <i className="bi bi-key"></i> API Keys
            </button>
            <button 
              className={clsx(styles.navBtn, activeTab === 'billing' && styles.active)}
              onClick={() => setActiveTab('billing')}
            >
              <i className="bi bi-credit-card"></i> Billing
            </button>
          </nav>
        </aside>

        <main className={clsx(styles.content, "glass-panel")}>
          {activeTab === 'profile' && (
            <motion.div 
              initial={{ opacity: 0, x: 10 }}
              animate={{ opacity: 1, x: 0 }}
              className={styles.section}
            >
              <h2 className={styles.sectionTitle}>User Profile</h2>
              <p className={styles.sectionDesc}>Update your personal information and email preferences.</p>
              
              <div className={styles.formGroup}>
                <label>Full Name</label>
                <input type="text" defaultValue={user?.full_name || 'Admin User'} className={styles.input} />
              </div>
              
              <div className={styles.formGroup}>
                <label>Email Address</label>
                <input type="email" defaultValue={user?.email || 'admin@example.com'} className={styles.input} />
              </div>
              
              <div className={styles.formActions}>
                <button className={styles.primaryBtn}>Save Changes</button>
              </div>
            </motion.div>
          )}

          {activeTab === 'organization' && (
            <motion.div 
              initial={{ opacity: 0, x: 10 }}
              animate={{ opacity: 1, x: 0 }}
              className={styles.section}
            >
              <h2 className={styles.sectionTitle}>Organization</h2>
              <p className={styles.sectionDesc}>Manage your team and workspace settings.</p>
              
              <div className={styles.formGroup}>
                <label>Organization Name</label>
                <input type="text" defaultValue="Acme Corp" className={styles.input} />
              </div>
              
              <h3 className={styles.subTitle}>Team Members</h3>
              <div className={styles.memberList}>
                <div className={styles.member}>
                  <div className={styles.memberAvatar}>
                    <i className="bi bi-person-fill"></i>
                  </div>
                  <div className={styles.memberInfo}>
                    <strong>{user?.full_name || 'Admin User'}</strong>
                    <span>{user?.email || 'admin@example.com'}</span>
                  </div>
                  <span className={styles.roleBadge}>Owner</span>
                </div>
              </div>
              
              <div className={styles.formActions}>
                <button className={styles.secondaryBtn}>Invite Member</button>
                <button className={styles.primaryBtn}>Save Changes</button>
              </div>
            </motion.div>
          )}

          {activeTab === 'api-keys' && (
            <motion.div 
              initial={{ opacity: 0, x: 10 }}
              animate={{ opacity: 1, x: 0 }}
              className={styles.section}
            >
              <h2 className={styles.sectionTitle}>Model Providers API Keys</h2>
              <p className={styles.sectionDesc}>Provide API keys for the LLMs that power your agents.</p>
              
              <div className={styles.formGroup}>
                <label>OpenAI API Key</label>
                <input 
                  type="password" 
                  placeholder="sk-..." 
                  className={styles.input}
                  id="openai-key" 
                />
                <p className="text-xs text-gray-400 mt-1">This key is stored securely in your workspace and used for LangGraph execution.</p>
              </div>
              
              <div className={styles.formActions}>
                <button 
                  className={styles.primaryBtn}
                  onClick={async (e) => {
                    const btn = e.target;
                    const val = document.getElementById('openai-key').value;
                    if (!val) return;
                    
                    const workspaceId = localStorage.getItem('current_workspace_id');
                    btn.textContent = 'Saving...';
                    try {
                      const { default: api } = await import('../utils/api');
                      await api.patch(`/workspaces/${workspaceId}/keys`, {
                        provider: 'openai',
                        api_key: val
                      });
                      btn.textContent = 'Saved!';
                      setTimeout(() => btn.textContent = 'Save Key', 2000);
                    } catch(err) {
                      console.error(err);
                      btn.textContent = 'Error';
                      setTimeout(() => btn.textContent = 'Save Key', 2000);
                    }
                  }}
                >
                  Save Key
                </button>
              </div>
            </motion.div>
          )}

          {activeTab === 'billing' && (
            <motion.div 
              initial={{ opacity: 0, x: 10 }}
              animate={{ opacity: 1, x: 0 }}
              className={styles.section}
            >
              <h2 className={styles.sectionTitle}>Billing</h2>
              <p className={styles.sectionDesc}>You are currently on the Free Tier.</p>
              
              <div className={styles.upgradeCard}>
                <div className={styles.upgradeInfo}>
                  <h3>Pro Plan</h3>
                  <p>Unlock unlimited agents and extended memory storage.</p>
                </div>
                <button className={styles.upgradeBtn}>Upgrade to Pro</button>
              </div>
            </motion.div>
          )}
        </main>
      </div>
    </div>
  );
};

export default Settings;
