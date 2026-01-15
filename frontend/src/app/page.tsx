'use client';

import { useEffect, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { fetchLatestReadiness } from '@/lib/api';
import { useAuthStore } from '@/stores/authStore';
import { useWebSocket } from '@/hooks/useWebSocket';

// Components
import { Header } from '@/components/dashboard/Header';
import { OverallScore } from '@/components/dashboard/OverallScore';
import { MetricCard } from '@/components/dashboard/MetricCard';
import { RecommendationList } from '@/components/dashboard/RecommendationList';

export default function HomePage() {
    const router = useRouter();
    const { user, isAuthenticated, isLoading: isAuthLoading, logout, isHydrated } = useAuthStore();

    // Auth Protection
    useEffect(() => {
        // Only redirect if hydration is complete and user is not authenticated
        if (isHydrated && !isAuthLoading && !isAuthenticated) {
            router.push('/auth/login');
        }
    }, [isHydrated, isAuthLoading, isAuthenticated, router]);

    const deviceId = user?.device_id;

    // State for real-time data
    const queryClient = useQueryClient();

    // Fetch Initial Data
    const { data: initialData, isLoading: isDataLoading, isError, error } = useQuery({
        queryKey: ['readiness', deviceId],
        queryFn: () => fetchLatestReadiness(deviceId || ''),
        enabled: !!deviceId,
        // Disable polling since we use WebSockets
        refetchOnWindowFocus: false,
    });

    // WebSocket Integration
    const handleWebSocketMessage = useCallback((newData: any) => {
        queryClient.setQueryData(['readiness', deviceId], newData);
    }, [queryClient, deviceId]);

    const { isConnected } = useWebSocket({
        deviceId: deviceId || null,
        onMessage: handleWebSocketMessage
    });

    // Loading State
    if (!isHydrated || isAuthLoading || (isAuthenticated && !initialData && isDataLoading)) {
        return (
            <div className="flex min-h-screen items-center justify-center bg-gray-50">
                <div className="text-center">
                    <div className="h-8 w-8 animate-spin rounded-full border-4 border-health-500 border-t-transparent mx-auto mb-4"></div>
                    <p className="text-health-700 font-medium">Loading Health Data...</p>
                </div>
            </div>
        );
    }

    if (!isAuthenticated) return null;

    if (isError) {
        const errMessage = (error as Error).message;
        const isNotFound = errMessage.includes('404') || errMessage.includes('Not Found');

        return (
            <div className="flex min-h-screen items-center justify-center bg-gray-50">
                <div className={`max-w-md p-6 bg-white rounded-xl shadow-lg border ${isNotFound ? 'border-blue-100' : 'border-red-100'} text-center`}>
                    <div className={`${isNotFound ? 'text-blue-500' : 'text-red-500'} text-4xl mb-4`}>{isNotFound ? '📡' : '⚠️'}</div>
                    <h2 className="text-xl font-bold text-gray-900 mb-2">{isNotFound ? 'Waiting for Data' : 'Connection Failed'}</h2>
                    <p className="text-gray-600 mb-4">{isNotFound ? `Listening for device: ${deviceId}...` : errMessage}</p>
                    <button onClick={logout} className="text-sm text-red-500 underline">Logout</button>
                </div>
            </div>
        );
    }

    const data = initialData;
    const readiness = data?.readiness;
    const recommendations = data?.recommendations || [];

    return (
        <main className="min-h-screen bg-gray-50 p-6 md:p-12 font-sans">
            <div className="max-w-5xl mx-auto space-y-8">

                <Header
                    userName={user?.name}
                    deviceId={deviceId}
                    isConnected={isConnected}
                    onLogout={logout}
                    role={user?.role}
                />

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    <OverallScore readiness={readiness} />

                    <div className="lg:col-span-2 grid grid-cols-2 sm:grid-cols-4 gap-4">
                        <MetricCard
                            title="Heart Rate"
                            value={data?.sensor_data?.heart_rate ?? "--"}
                            unit="BPM"
                            icon="❤️"
                            trend={(readiness?.z_scores?.heart_rate ?? 0) > 0 ? "High" : "Normal"}
                        />
                        <MetricCard
                            title="Steps"
                            value={data?.sensor_data?.steps ?? "--"}
                            unit="steps"
                            icon="👣"
                            trend="Live"
                        />
                        <MetricCard
                            title="Sleep"
                            value={readiness?.sleep_score ? Math.round(readiness.sleep_score) : "--"}
                            unit="score"
                            icon="😴"
                        />
                        <MetricCard
                            title="HRV"
                            value={readiness?.hrv_score ? Math.round(readiness.hrv_score) : "--"}
                            unit="ms"
                            icon="⚡️"
                        />
                    </div>
                </div>

                <RecommendationList recommendations={recommendations} />
            </div>
        </main>
    );
}