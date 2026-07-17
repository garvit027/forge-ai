import React from 'react';
import styles from './KanbanBoard.module.css';

const mockTasks = [
  { id: '1', title: 'Define Database Schema', status: 'done', assignee: 'CEO Agent', type: 'planning' },
  { id: '2', title: 'Setup Authentication endpoints', status: 'in_progress', assignee: 'Backend Dev', type: 'development' },
  { id: '3', title: 'Create Login UI', status: 'todo', assignee: 'Frontend Dev', type: 'development' },
  { id: '4', title: 'Review Auth Flow', status: 'todo', assignee: 'Reviewer', type: 'review' },
];

const columns = [
  { id: 'todo', title: 'To Do' },
  { id: 'in_progress', title: 'In Progress' },
  { id: 'review', title: 'In Review' },
  { id: 'done', title: 'Done' },
];

const KanbanBoard = () => {
  return (
    <div className={styles.kanbanContainer}>
      {columns.map(col => {
        const columnTasks = mockTasks.filter(t => 
          (col.id === 'review' && t.type === 'review' && t.status !== 'done') ? true : 
          t.status === col.id
        );
        
        return (
          <div key={col.id} className={styles.column}>
            <div className={styles.columnHeader}>
              {col.title}
              <span className={styles.taskCount}>{columnTasks.length}</span>
            </div>
            
            {columnTasks.map(task => (
              <div key={task.id} className={styles.taskCard}>
                <div className={styles.taskCardHeader}>
                  <span className={styles.taskTitle}>{task.title}</span>
                </div>
                <div className={styles.taskAssignee}>
                  <div className={styles.assigneeAvatar}>
                    {task.assignee.charAt(0)}
                  </div>
                  {task.assignee}
                </div>
              </div>
            ))}
          </div>
        );
      })}
    </div>
  );
};

export default KanbanBoard;
