'use client';

interface ScoreRingProps {
    score: number;
    size?: number;
    strokeWidth?: number;
}

export function ScoreRing({ score, size = 192, strokeWidth = 12 }: ScoreRingProps) {
    const radius = (size - strokeWidth) / 2;
    const circumference = 2 * Math.PI * radius;
    const offset = circumference - (score / 100) * circumference;

    // Color based on score
    const getColor = () => {
        if (score >= 70) return '#4ade80'; // health-400
        if (score >= 40) return '#facc15'; // yellow-400
        return '#f87171'; // red-400
    };

    const getGlowColor = () => {
        if (score >= 70) return 'drop-shadow-[0_0_15px_rgba(74,222,128,0.5)]';
        if (score >= 40) return 'drop-shadow-[0_0_15px_rgba(250,204,21,0.5)]';
        return 'drop-shadow-[0_0_15px_rgba(248,113,113,0.5)]';
    };

    return (
        <div className="relative" style={{ width: size, height: size }}>
            <svg
                className={`transform -rotate-90 ${getGlowColor()}`}
                width={size}
                height={size}
            >
                {/* Background ring */}
                <circle
                    cx={size / 2}
                    cy={size / 2}
                    r={radius}
                    fill="transparent"
                    stroke="rgba(255,255,255,0.1)"
                    strokeWidth={strokeWidth}
                />
                {/* Score ring */}
                <circle
                    cx={size / 2}
                    cy={size / 2}
                    r={radius}
                    fill="transparent"
                    stroke={getColor()}
                    strokeWidth={strokeWidth}
                    strokeLinecap="round"
                    strokeDasharray={circumference}
                    strokeDashoffset={offset}
                    className="score-ring"
                    style={
                        {
                            '--score-offset': offset,
                        } as React.CSSProperties
                    }
                />
            </svg>
            {/* Score text */}
            <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span
                    className="text-5xl font-bold"
                    style={{ color: getColor() }}
                >
                    {Math.round(score)}
                </span>
                <span className="text-sm text-white/60">of 100</span>
            </div>
        </div>
    );
}
