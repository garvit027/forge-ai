import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import useAuthStore from '../store/authStore';
import api from '../utils/api';
import styles from './Auth.module.css';
import clsx from 'clsx';

export default function Register() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [orgMode, setOrgMode] = useState('create'); // 'create' or 'join'
  const [orgName, setOrgName] = useState('');
  const [orgId, setOrgId] = useState('');
  
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const setAuth = useAuthStore((state) => state.setAuth);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const payload = {
        email,
        password,
        full_name: fullName,
      };

      if (orgMode === 'create') {
        payload.org_name = orgName;
      } else {
        payload.org_id = orgId;
      }

      const response = await api.post('/auth/register', payload);

      const { access_token, user, workspace_id } = response.data;
      setAuth(access_token, user, workspace_id);
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.detail || 'Registration failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.authContainer}>
      <div className={styles.authCard}>
        <div className={styles.authHeader}>
          <h2 className={styles.authTitle}>Forge AI</h2>
          <p className={styles.authSubtitle}>Create your account</p>
        </div>

        {error && (
          <div className={styles.authError}>
            {error}
          </div>
        )}

        <div className={styles.toggleGroup}>
          <button 
            className={clsx(styles.toggleBtn, { [styles.active]: orgMode === 'create' })}
            onClick={() => setOrgMode('create')}
          >
            New Organization
          </button>
          <button 
            className={clsx(styles.toggleBtn, { [styles.active]: orgMode === 'join' })}
            onClick={() => setOrgMode('join')}
          >
            Join Existing
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className={styles.authFormGroup}>
            <label className={styles.authLabel}>Full Name</label>
            <input
              type="text"
              required
              className={styles.authInput}
              placeholder="Jane Doe"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
            />
          </div>

          {orgMode === 'create' ? (
            <div className={styles.authFormGroup}>
              <label className={styles.authLabel}>Organization Name</label>
              <input
                type="text"
                required
                className={styles.authInput}
                placeholder="Acme Corp"
                value={orgName}
                onChange={(e) => setOrgName(e.target.value)}
              />
            </div>
          ) : (
            <div className={styles.authFormGroup}>
              <label className={styles.authLabel}>Organization ID</label>
              <input
                type="text"
                required
                className={styles.authInput}
                placeholder="Enter Organization ID"
                value={orgId}
                onChange={(e) => setOrgId(e.target.value)}
              />
            </div>
          )}

          <div className={styles.authFormGroup}>
            <label className={styles.authLabel}>Email</label>
            <input
              type="email"
              required
              className={styles.authInput}
              placeholder="you@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          <div className={styles.authFormGroup}>
            <label className={styles.authLabel}>Password</label>
            <input
              type="password"
              required
              className={styles.authInput}
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className={styles.authSubmitBtn}
          >
            {loading ? 'Creating Account...' : 'Sign Up'}
          </button>
        </form>

        <p className={styles.authFooter}>
          Already have an account?{' '}
          <Link to="/login" className={styles.authLink}>
            Sign in here
          </Link>
        </p>
      </div>
    </div>
  );
}
