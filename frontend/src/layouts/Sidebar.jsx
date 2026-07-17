import React from 'react';
import { NavLink } from 'react-router-dom';
import clsx from 'clsx';
import styles from './Sidebar.module.css';

const Sidebar = () => {
  const navItems = [
    { name: 'Dashboard', path: '/', icon: 'bi-grid-1x2' },
    { name: 'Projects', path: '/projects', icon: 'bi-folder2-open' },
    { name: 'Agent Center', path: '/agents', icon: 'bi-cpu' },
    { name: 'Memory Explorer', path: '/memory', icon: 'bi-database' },
    { name: 'Analytics', path: '/analytics', icon: 'bi-graph-up' },
    { name: 'Settings', path: '/settings', icon: 'bi-gear' },
  ];

  return (
    <aside className={clsx(styles.sidebar, "glass-panel")}>
      <div className={styles.logo}>
        <i className={clsx("bi bi-layers-fill", styles.logoIcon)}></i>
        Forge AI
      </div>
      
      <nav className={styles.nav}>
        {navItems.map(item => (
          <NavLink
            key={item.name}
            to={item.path}
            className={({ isActive }) => clsx(styles.navItem, { [styles.active]: isActive })}
          >
            <i className={clsx("bi", item.icon, styles.navIcon)}></i>
            {item.name}
          </NavLink>
        ))}
      </nav>

      <div className={styles.footer}>
        <i className="bi bi-person-circle"></i>
        <span>Admin User</span>
      </div>
    </aside>
  );
};

export default Sidebar;
