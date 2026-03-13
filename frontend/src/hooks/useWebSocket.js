import { useEffect, useRef } from 'react';

const useWebSocket = (user_id, onUpdate) => {
    const socketRef = useRef(null);
    const reconnectTimeoutRef = useRef(null);
    const reconnectDelayRef = useRef(1000); // Start with 1 second

    const connect = () => {
        if (!user_id) return;

        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const host = window.location.host;
        const wsUrl = `${protocol}//${host}/ws/${user_id}`;

        console.log(`🔌 Attempting WebSocket connection to ${wsUrl}`);
        const socket = new WebSocket(wsUrl);
        socketRef.current = socket;

        socket.onopen = () => {
            console.log('🚀 WebSocket Connection Established');
            reconnectDelayRef.current = 1000; // Reset delay on success
        };

        socket.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                if (data.type === 'HEARTBEAT') {
                    // console.log('💓 Heartbeat received');
                    return;
                }
                console.log('📡 Live Update Received:', data);
                if (onUpdate) {
                    onUpdate(data);
                }
            } catch (err) {
                console.error('❌ Failed to parse WebSocket message:', err);
            }
        };

        socket.onerror = (error) => {
            console.error('⚠️ WebSocket Error:', error);
            socket.close(); // Trigger onclose for reconnection
        };

        socket.onclose = (event) => {
            console.log(`🔌 WebSocket Closed (Code: ${event.code}). Reconnecting in ${reconnectDelayRef.current}ms...`);

            // Exponential backoff
            reconnectTimeoutRef.current = setTimeout(() => {
                reconnectDelayRef.current = Math.min(reconnectDelayRef.current * 2, 30000); // Max 30s
                connect();
            }, reconnectDelayRef.current);
        };
    };

    useEffect(() => {
        connect();

        return () => {
            if (reconnectTimeoutRef.current) {
                clearTimeout(reconnectTimeoutRef.current);
            }
            if (socketRef.current) {
                socketRef.current.onclose = null; // Prevent reconnection on intentional unmount
                socketRef.current.close();
            }
        };
    }, [user_id]); // Only re-run if user_id changes
};

export default useWebSocket;
