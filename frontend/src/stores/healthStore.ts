/**
 * Zustand store for global health state management
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { ReadinessScore, NutritionRecommendation } from '@/lib/types';

interface HealthState {
    // Device
    deviceId: string;
    setDeviceId: (id: string) => void;

    // Sync status
    lastSync: Date | null;
    pendingSync: number;
    updateSyncStatus: (synced: Date, pending?: number) => void;

    // Cached readiness (for offline)
    cachedReadiness: ReadinessScore | null;
    cachedRecommendations: NutritionRecommendation[];
    setCachedData: (
        readiness: ReadinessScore,
        recommendations: NutritionRecommendation[]
    ) => void;

    // User preferences
    notificationsEnabled: boolean;
    toggleNotifications: () => void;
}

export const useHealthStore = create<HealthState>()(
    persist(
        (set) => ({
            // Default to test device
            deviceId: 'test-device-001',
            setDeviceId: (id) => set({ deviceId: id }),

            lastSync: null,
            pendingSync: 0,
            updateSyncStatus: (synced, pending = 0) =>
                set({ lastSync: synced, pendingSync: pending }),

            cachedReadiness: null,
            cachedRecommendations: [],
            setCachedData: (readiness, recommendations) =>
                set({ cachedReadiness: readiness, cachedRecommendations: recommendations }),

            notificationsEnabled: true,
            toggleNotifications: () =>
                set((state) => ({ notificationsEnabled: !state.notificationsEnabled })),
        }),
        {
            name: 'health-store',
            // Only persist these fields
            partialize: (state) => ({
                deviceId: state.deviceId,
                cachedReadiness: state.cachedReadiness,
                cachedRecommendations: state.cachedRecommendations,
                notificationsEnabled: state.notificationsEnabled,
            }),
        }
    )
);
