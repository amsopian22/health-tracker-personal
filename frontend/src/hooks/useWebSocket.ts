import { useEffect, useRef, useState, useCallback } from 'react';

const API_URL = process.env.NEXT_PUBLIC_API_URL || '';
// Convert http/https to ws/wss, ensuring we use IPv4 127.0.0.1 to avoid localhost IPv6 issues
const WS_URL = 'ws://127.0.0.1:8000';

interface WebSocketOptions {
    onMessage: (data: any) => void;
    deviceId: string | null;
}

export function useWebSocket({ onMessage, deviceId }: WebSocketOptions) {
    const [isConnected, setIsConnected] = useState(false);
    const wsRef = useRef<WebSocket | null>(null);
    const reconnectTimeoutRef = useRef<NodeJS.Timeout>();

    const connect = useCallback(() => {
        if (!deviceId) return;

        try {
            const ws = new WebSocket(`${WS_URL}/api/v1/sensor/ws/${deviceId}`);

            ws.onopen = () => {
                console.log('UseWebSocket: Connected');
                setIsConnected(true);
            };

            ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    onMessage(data);
                } catch (error) {
                    console.error('WebSocket message parse error:', error);
                }
            };

            ws.onclose = () => {
                console.log('UseWebSocket: Disconnected');
                setIsConnected(false);
                // Auto reconnect after 3 seconds
                reconnectTimeoutRef.current = setTimeout(() => {
                    console.log('UseWebSocket: Reconnecting...');
                    connect();
                }, 3000);
            };

            ws.onerror = (error) => {
                console.error('WebSocket error:', error);
                ws.close();
            };

            wsRef.current = ws;
        } catch (error) {
            console.error('WebSocket Connection Failed:', error);
        }
    }, [deviceId, onMessage]);

    useEffect(() => {
        connect();

        return () => {
            if (wsRef.current) {
                wsRef.current.close();
            }
            if (reconnectTimeoutRef.current) {
                clearTimeout(reconnectTimeoutRef.current);
            }
        };
    }, [connect]);

    return { isConnected };
}
