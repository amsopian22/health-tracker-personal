import { create } from 'zustand';
import { persist } from 'zustand/middleware';

const API_URL = process.env.NEXT_PUBLIC_API_URL || '';

interface User {
    id: string;
    email: string;
    name: string;
    device_id: string;
    is_active: boolean;
    role: string;
}

interface AuthState {
    user: User | null;
    token: string | null;
    isAuthenticated: boolean;
    isLoading: boolean;
    isHydrated: boolean;
    setHydrated: (state: boolean) => void;

    login: (credentials: any) => Promise<void>;
    googleLogin: (idToken: string) => Promise<void>;
    register: (data: any) => Promise<void>;
    logout: () => void;
    clearError: () => void;
}

export const useAuthStore = create<AuthState>()(
    persist(
        (set, get) => ({
            user: null,
            token: null,
            isAuthenticated: false,
            isLoading: false,
            error: null,
            isHydrated: false,

            setHydrated: (state: boolean) => set({ isHydrated: state }),

            login: async ({ email, password }) => {
                set({ isLoading: true, error: null });
                try {
                    const formData = new FormData();
                    formData.append('username', email);
                    formData.append('password', password);

                    const res = await fetch(`${API_URL}/api/auth/login`, {
                        method: 'POST',
                        body: formData,
                    });

                    if (!res.ok) {
                        const data = await res.json();
                        throw new Error(data.detail || 'Login failed');
                    }

                    const data = await res.json();
                    const token = data.access_token;

                    // Get User Profile
                    const profileRes = await fetch(`${API_URL}/api/auth/me`, {
                        headers: {
                            Authorization: `Bearer ${token}`,
                        },
                    });

                    if (!profileRes.ok) {
                        throw new Error('Failed to fetch user profile');
                    }

                    const user = await profileRes.json();

                    set({ user, token, isAuthenticated: true, isLoading: false });
                } catch (err: any) {
                    set({ error: err.message, isLoading: false });
                    throw err;
                }
            },

            googleLogin: async (idToken) => {
                set({ isLoading: true, error: null });
                try {
                    const res = await fetch(`${API_URL}/api/auth/google`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ id_token: idToken }),
                    });

                    if (!res.ok) {
                        const data = await res.json();
                        throw new Error(data.detail || 'Google Login failed');
                    }

                    const data = await res.json();
                    const token = data.access_token;

                    // Get User Profile
                    const profileRes = await fetch(`${API_URL}/api/auth/me`, {
                        headers: {
                            Authorization: `Bearer ${token}`,
                        },
                    });

                    if (!profileRes.ok) throw new Error('Failed to fetch user profile');

                    const user = await profileRes.json();

                    set({ user, token, isAuthenticated: true, isLoading: false });
                } catch (err: any) {
                    set({ error: err.message, isLoading: false });
                    throw err;
                }
            },

            register: async (userData) => {
                set({ isLoading: true, error: null });
                try {
                    const res = await fetch(`${API_URL}/api/auth/register`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify(userData),
                    });

                    if (!res.ok) {
                        const data = await res.json();
                        throw new Error(data.detail || 'Registration failed');
                    }

                    // Auto login after register? Or redirect to login.
                    // For now just finish success
                    set({ isLoading: false });
                } catch (err: any) {
                    set({ error: err.message, isLoading: false });
                    throw err;
                }
            },

            logout: () => {
                set({ user: null, token: null, isAuthenticated: false });
            },

            clearError: () => set({ error: null }),
        }),
        {
            name: 'auth-storage',
            partialize: (state) => ({ token: state.token, user: state.user, isAuthenticated: state.isAuthenticated }),
            onRehydrateStorage: () => (state) => {
                state?.setHydrated(true);
            },
        }
    )
);
