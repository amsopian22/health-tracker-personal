'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/stores/authStore';

import { useGoogleLogin } from '@react-oauth/google';

export default function RegisterPage() {
    const router = useRouter();
    const { register, googleLogin, isLoading, error } = useAuthStore();

    const [formData, setFormData] = useState({
        email: '',
        password: '',
        name: '',
        device_id: '',
        age: '',
        weight_kg: '',
        height_cm: '',
    });

    const handleGoogleLogin = useGoogleLogin({
        onSuccess: async (tokenResponse) => {
            try {
                await googleLogin(tokenResponse.access_token);
                alert("Account verified! Redirecting...");
                router.push('/');
            } catch (err: any) {
                console.error('Google Signup Error', err);
                alert(`Google Signup Error: ${err.message || 'Unknown error'}`);
            }
        },
        onError: () => {
            console.error('Google Signup Failed');
            alert('Google Signup Failed from Google');
        }
    });

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setFormData({ ...formData, [e.target.name]: e.target.value });
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            // Convert types appropriately
            await register({
                ...formData,
                age: formData.age ? parseInt(formData.age) : undefined,
                weight_kg: formData.weight_kg ? parseFloat(formData.weight_kg) : undefined,
                height_cm: formData.height_cm ? parseFloat(formData.height_cm) : undefined,
            });
            alert('Registration successful! Please login.');
            router.push('/auth/login');
        } catch (err) {
            // Error handled by store
        }
    };

    return (
        <main className="min-h-screen flex items-center justify-center p-4 py-8">
            <div className="glass-card w-full max-w-lg p-8 relative overflow-hidden">
                {/* Decorative Background Blur */}
                <div className="absolute top-0 left-0 -ml-16 -mt-16 w-40 h-40 bg-health-500/20 rounded-full blur-3xl"></div>
                <div className="absolute bottom-0 right-0 -mr-16 -mb-16 w-40 h-40 bg-vitality-500/20 rounded-full blur-3xl"></div>

                <h1 className="text-3xl font-bold mb-2 text-center gradient-text">Create Account</h1>
                <p className="text-center text-gray-400 mb-8 text-sm">Join the health revolution</p>

                <form onSubmit={handleSubmit} className="space-y-4 relative z-10">
                    {error && (
                        <div className="bg-red-500/10 border border-red-500/20 text-red-400 p-3 rounded-lg text-sm text-center">
                            {error}
                        </div>
                    )}

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                            <label className="block text-sm font-medium text-gray-300 mb-1">Full Name</label>
                            <input
                                name="name"
                                required
                                className="w-full bg-white/5 border border-white/10 rounded-lg p-3 text-white placeholder-gray-500 focus:outline-none focus:border-health-500 focus:ring-1 focus:ring-health-500 transition-all"
                                placeholder="John Doe"
                                value={formData.name}
                                onChange={handleChange}
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-300 mb-1">Device ID</label>
                            <input
                                name="device_id"
                                required
                                className="w-full bg-white/5 border border-white/10 rounded-lg p-3 text-white placeholder-gray-500 focus:outline-none focus:border-health-500 focus:ring-1 focus:ring-health-500 transition-all"
                                placeholder="Serial Number"
                                value={formData.device_id}
                                onChange={handleChange}
                            />
                        </div>
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-gray-300 mb-1">Email</label>
                        <input
                            type="email"
                            name="email"
                            required
                            className="w-full bg-white/5 border border-white/10 rounded-lg p-3 text-white placeholder-gray-500 focus:outline-none focus:border-health-500 focus:ring-1 focus:ring-health-500 transition-all"
                            placeholder="you@example.com"
                            value={formData.email}
                            onChange={handleChange}
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-gray-300 mb-1">Password</label>
                        <input
                            type="password"
                            name="password"
                            required
                            className="w-full bg-white/5 border border-white/10 rounded-lg p-3 text-white placeholder-gray-500 focus:outline-none focus:border-health-500 focus:ring-1 focus:ring-health-500 transition-all"
                            placeholder="Min 8 characters"
                            value={formData.password}
                            onChange={handleChange}
                        />
                    </div>

                    <div className="grid grid-cols-3 gap-4">
                        <div>
                            <label className="block text-sm font-medium text-gray-300 mb-1">Age</label>
                            <input
                                type="number"
                                name="age"
                                className="w-full bg-white/5 border border-white/10 rounded-lg p-3 text-white placeholder-gray-500 focus:outline-none focus:border-health-500 focus:ring-1 focus:ring-health-500 transition-all"
                                placeholder="25"
                                value={formData.age}
                                onChange={handleChange}
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-300 mb-1">Weight (kg)</label>
                            <input
                                type="number"
                                name="weight_kg"
                                className="w-full bg-white/5 border border-white/10 rounded-lg p-3 text-white placeholder-gray-500 focus:outline-none focus:border-health-500 focus:ring-1 focus:ring-health-500 transition-all"
                                placeholder="70"
                                value={formData.weight_kg}
                                onChange={handleChange}
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-300 mb-1">Height (cm)</label>
                            <input
                                type="number"
                                name="height_cm"
                                className="w-full bg-white/5 border border-white/10 rounded-lg p-3 text-white placeholder-gray-500 focus:outline-none focus:border-health-500 focus:ring-1 focus:ring-health-500 transition-all"
                                placeholder="175"
                                value={formData.height_cm}
                                onChange={handleChange}
                            />
                        </div>
                    </div>

                    <button
                        type="submit"
                        disabled={isLoading}
                        className="w-full bg-gradient-to-r from-health-600 to-health-500 hover:from-health-500 hover:to-health-400 text-white font-semibold py-3 rounded-lg shadow-lg shadow-health-500/20 transition-all transform active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed mt-4"
                    >
                        {isLoading ? 'Creating Account...' : 'Create Account'}
                    </button>

                    <div className="relative mt-6">
                        <div className="absolute inset-0 flex items-center">
                            <div className="w-full border-t border-gray-600/50"></div>
                        </div>
                        <div className="relative flex justify-center text-sm">
                            <span className="px-2 bg-transparent text-gray-500">Or register with</span>
                        </div>
                    </div>

                    <button
                        type="button"
                        onClick={() => handleGoogleLogin()}
                        className="w-full bg-white hover:bg-gray-50 text-gray-800 font-semibold py-3 rounded-lg border border-gray-300 shadow-sm transition-all transform active:scale-95 flex items-center justify-center mt-4"
                    >
                        <svg className="w-5 h-5 mr-3" viewBox="0 0 24 24">
                            <path
                                d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
                                fill="#4285F4"
                            />
                            <path
                                d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
                                fill="#34A853"
                            />
                            <path
                                d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
                                fill="#FBBC05"
                            />
                            <path
                                d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
                                fill="#EA4335"
                            />
                        </svg>
                        Sign up with Google
                    </button>
                </form>

                <p className="mt-6 text-center text-sm text-gray-400">
                    Already have an account?{' '}
                    <Link href="/auth/login" className="text-health-400 hover:text-health-300 font-medium transition-colors">
                        Sign In
                    </Link>
                </p>
            </div>
        </main>
    );
}
