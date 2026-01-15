/**
 * Offline-first sync logic using IndexedDB
 *
 * Strategy:
 * 1. All sensor data is first stored in IndexedDB
 * 2. When online, background sync uploads unsynced records
 * 3. Conflict resolution: server data takes precedence
 */
import { openDB, type DBSchema, type IDBPDatabase } from 'idb';
import type { LocalSensorRecord, SensorDataInput } from './types';
import { batchSync } from './api';

// ============================================================================
// IndexedDB Schema
// ============================================================================

interface HealthDB extends DBSchema {
    sensorData: {
        key: string;
        value: LocalSensorRecord;
        indexes: {
            'by-synced': boolean;
            'by-timestamp': string;
        };
    };
    syncQueue: {
        key: string;
        value: {
            id: string;
            data: SensorDataInput;
            attempts: number;
            createdAt: string;
        };
    };
}

const DB_NAME = 'health-orchestrator';
const DB_VERSION = 1;

// ============================================================================
// Database Initialization
// ============================================================================

let dbInstance: IDBPDatabase<HealthDB> | null = null;

async function getDB(): Promise<IDBPDatabase<HealthDB>> {
    if (dbInstance) return dbInstance;

    dbInstance = await openDB<HealthDB>(DB_NAME, DB_VERSION, {
        upgrade(db) {
            // Sensor data store
            const sensorStore = db.createObjectStore('sensorData', {
                keyPath: 'id',
            });
            sensorStore.createIndex('by-synced', 'synced');
            sensorStore.createIndex('by-timestamp', 'created_at');

            // Sync queue store
            db.createObjectStore('syncQueue', { keyPath: 'id' });
        },
    });

    return dbInstance;
}

// ============================================================================
// Local Data Operations
// ============================================================================

/**
 * Save sensor data locally (offline-first)
 */
export async function saveLocalSensorData(
    data: SensorDataInput
): Promise<string> {
    const db = await getDB();
    const id = crypto.randomUUID();

    const record: LocalSensorRecord = {
        ...data,
        id,
        synced: false,
        created_at: new Date().toISOString(),
    };

    await db.put('sensorData', record);

    // Add to sync queue
    await db.put('syncQueue', {
        id,
        data,
        attempts: 0,
        createdAt: record.created_at,
    });

    return id;
}

/**
 * Get all unsynced records
 */
export async function getUnsyncedRecords(): Promise<LocalSensorRecord[]> {
    const db = await getDB();
    return db.getAllFromIndex('sensorData', 'by-synced', false);
}

/**
 * Mark records as synced
 */
export async function markAsSynced(ids: string[]): Promise<void> {
    const db = await getDB();
    const tx = db.transaction('sensorData', 'readwrite');

    await Promise.all(
        ids.map(async (id) => {
            const record = await tx.store.get(id);
            if (record) {
                record.synced = true;
                await tx.store.put(record);
            }
        })
    );

    await tx.done;
}

/**
 * Clear sync queue for successful syncs
 */
export async function clearSyncQueue(ids: string[]): Promise<void> {
    const db = await getDB();
    const tx = db.transaction('syncQueue', 'readwrite');

    await Promise.all(ids.map((id) => tx.store.delete(id)));
    await tx.done;
}

// ============================================================================
// Sync Orchestration
// ============================================================================

/**
 * Perform background sync of all pending data
 */
export async function performSync(): Promise<{
    synced: number;
    failed: number;
}> {
    const unsynced = await getUnsyncedRecords();

    if (unsynced.length === 0) {
        return { synced: 0, failed: 0 };
    }

    try {
        // Convert to API format
        const readings: SensorDataInput[] = unsynced.map((record) => ({
            heart_rate: record.heart_rate,
            steps: record.steps,
            calories_burned: record.calories_burned,
            sleep_minutes: record.sleep_minutes,
            hrv_ms: record.hrv_ms,
            spo2: record.spo2,
            device_id: record.device_id,
            timestamp: record.timestamp,
        }));

        // Batch sync to server
        const result = await batchSync(readings);

        // Mark as synced
        if (result.processed > 0) {
            const syncedIds = unsynced.slice(0, result.processed).map((r) => r.id);
            await markAsSynced(syncedIds);
            await clearSyncQueue(syncedIds);
        }

        return {
            synced: result.processed,
            failed: result.errors.length,
        };
    } catch (error) {
        console.error('Sync failed:', error);
        return { synced: 0, failed: unsynced.length };
    }
}

// ============================================================================
// Online/Offline Detection
// ============================================================================

/**
 * Setup online event listeners for automatic sync
 */
export function setupAutoSync(onSync?: (result: { synced: number }) => void): () => void {
    const handleOnline = async () => {
        console.log('Back online, syncing...');
        const result = await performSync();
        onSync?.(result);
    };

    window.addEventListener('online', handleOnline);

    // Cleanup function
    return () => {
        window.removeEventListener('online', handleOnline);
    };
}

/**
 * Register background sync with Service Worker (if supported)
 */
export async function registerBackgroundSync(): Promise<boolean> {
    if ('serviceWorker' in navigator && 'sync' in window.ServiceWorkerRegistration.prototype) {
        try {
            const registration = await navigator.serviceWorker.ready;
            // @ts-expect-error - sync is not in all TS definitions
            await registration.sync.register('health-data-sync');
            return true;
        } catch {
            console.warn('Background sync registration failed');
            return false;
        }
    }
    return false;
}
