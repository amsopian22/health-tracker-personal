'use client';

interface SyncStatusProps {
    lastSync: Date | null;
    isOnline: boolean;
}

export function SyncStatus({ lastSync, isOnline }: SyncStatusProps) {
    const formatLastSync = (date: Date | null) => {
        if (!date) return 'Never';
        const now = new Date();
        const diff = now.getTime() - date.getTime();
        const minutes = Math.floor(diff / 60000);

        if (minutes < 1) return 'Just now';
        if (minutes < 60) return `${minutes}m ago`;
        const hours = Math.floor(minutes / 60);
        if (hours < 24) return `${hours}h ago`;
        return date.toLocaleDateString();
    };

    return (
        <div className="flex items-center gap-2">
            <div
                className={`w-2 h-2 rounded-full ${isOnline ? 'bg-health-400 sync-indicator' : 'bg-red-400'
                    }`}
            />
            <span className="text-xs text-white/60">
                {isOnline ? `Synced ${formatLastSync(lastSync)}` : 'Offline'}
            </span>
        </div>
    );
}
