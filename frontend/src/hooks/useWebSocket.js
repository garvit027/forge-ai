import { useState, useEffect, useRef, useCallback } from 'react';
import useAuthStore from '../store/authStore';

const WS_URL = 'ws://localhost:18080/api/v1/ws/projects';

export const useWebSocket = (projectId) => {
  const [isConnected, setIsConnected] = useState(false);
  const [messages, setMessages] = useState([]);
  const wsRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const { token } = useAuthStore.getState();

  const connect = useCallback(() => {
    if (!projectId || !token) return;

    // Use a token or standard connection. We don't have auth on WS currently, 
    // but typically we'd pass token in protocols or as a first message.
    const ws = new WebSocket(`${WS_URL}/${projectId}`);
    
    ws.onopen = () => {
      console.log(`WebSocket connected for project ${projectId}`);
      setIsConnected(true);
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        setMessages((prev) => [...prev, data]);
      } catch (e) {
        console.error('Failed to parse websocket message', e);
      }
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
      setIsConnected(false);
      // Auto-reconnect after 3 seconds
      reconnectTimeoutRef.current = setTimeout(connect, 3000);
    };

    ws.onerror = (error) => {
      console.error('WebSocket Error', error);
      ws.close();
    };

    wsRef.current = ws;
  }, [projectId, token]);

  useEffect(() => {
    connect();

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [connect]);

  // Method to clear messages if needed
  const clearMessages = useCallback(() => setMessages([]), []);

  return { isConnected, messages, clearMessages };
};
