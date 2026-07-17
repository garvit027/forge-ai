import { create } from 'zustand';
import { jwtDecode } from 'jwt-decode';

const useAuthStore = create((set, get) => ({
  token: localStorage.getItem('token') || null,
  user: localStorage.getItem('user') ? JSON.parse(localStorage.getItem('user')) : null,
  workspaceId: localStorage.getItem('workspaceId') || null,
  isAuthenticated: !!localStorage.getItem('token'),
  
  setAuth: (token, user, workspaceId) => {
    localStorage.setItem('token', token);
    localStorage.setItem('user', JSON.stringify(user));
    localStorage.setItem('workspaceId', workspaceId);
    set({ token, user, workspaceId, isAuthenticated: true });
  },
  
  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    localStorage.removeItem('workspaceId');
    set({ token: null, user: null, workspaceId: null, isAuthenticated: false });
  },
  
  checkTokenExpiration: () => {
    const { token, logout } = get();
    if (token) {
      const decoded = jwtDecode(token);
      if (decoded.exp * 1000 < Date.now()) {
        logout();
      }
    }
  }
}));

export default useAuthStore;
