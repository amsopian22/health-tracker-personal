import React from 'react';

interface HeaderProps {
    userName?: string;
    deviceId?: string;
    isConnected: boolean;
    onLogout: () => void;
    role?: string;
}

export function Header({ userName, deviceId, isConnected, onLogout, role }: HeaderProps) {
    return (
        <header className="flex flex-col md:flex-row justify-between items-center bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
            <div>
                <div className="flex items-center gap-3">
                    <h1 className="text-2xl font-bold text-gray-900">Health Dashboard</h1>
                    {role === 'admin' && (
                        <a href="/admin" className="px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-xs font-bold hover:bg-purple-200 transition-colors">
                            Admin Mode
                        </a>
                    )}
                </div>
                <p className="text-gray-500 text-sm mt-1">
                    Welcome back, <span className="font-semibold">{userName}</span>
                </p>
            </div>
            <div className="mt-4 md:mt-0 flex items-center space-x-4">
                <div className="flex items-center space-x-2">
                    <div className="flex flex-col items-end">
                        <span className="text-xs text-gray-400">Device ID</span>
                        <span className="font-mono text-health-600 bg-health-50 px-2 py-0.5 rounded text-xs">
                            {deviceId}
                        </span>
                    </div>
                </div>
                <div className="flex items-center space-x-2 bg-gray-50 px-3 py-1.5 rounded-lg border border-gray-200">
                    <span className={`relative flex h-2.5 w-2.5`}>
                        {isConnected && (
                            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                        )}
                        <span
                            className={`relative inline-flex rounded-full h-2.5 w-2.5 ${isConnected ? 'bg-green-500' : 'bg-red-500'
                                }`}
                        ></span>
                    </span>
                    <span
                        className={`text-xs font-medium ${isConnected ? 'text-green-700' : 'text-red-700'
                            }`}
                    >
                        {isConnected ? 'Live Sync' : 'Offline'}
                    </span>
                </div>
                <button
                    onClick={onLogout}
                    className="bg-gray-100 hover:bg-gray-200 text-gray-600 px-4 py-2 rounded-lg text-sm font-medium transition-colors"
                >
                    Logout
                </button>
            </div>
        </header>
    );
}
