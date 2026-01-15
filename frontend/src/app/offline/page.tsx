import Link from 'next/link';

export default function OfflinePage() {
    return (
        <main className="min-h-screen flex items-center justify-center">
            <div className="container-mobile text-center">
                <div className="glass-card p-8">
                    <div className="text-6xl mb-4">📡</div>
                    <h1 className="text-2xl font-bold text-white mb-2">
                        You&apos;re Offline
                    </h1>
                    <p className="text-white/60 mb-6">
                        Don&apos;t worry! Your health data is safely stored locally.
                        Reconnect to sync your latest data.
                    </p>
                    <Link
                        href="/"
                        className="inline-block px-6 py-3 bg-health-600 hover:bg-health-700 rounded-xl font-medium transition-colors"
                    >
                        Try Again
                    </Link>
                </div>
            </div>
        </main>
    );
}
