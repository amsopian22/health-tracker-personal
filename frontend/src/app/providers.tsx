'use client';

import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState, type ReactNode } from 'react';
import { GoogleOAuthProvider } from '@react-oauth/google';

export function Providers({ children }: { children: ReactNode }) {
    const [queryClient] = useState(
        () =>
            new QueryClient({
                defaultOptions: {
                    queries: {
                        staleTime: 60 * 1000,
                        gcTime: 5 * 60 * 1000,
                        refetchOnWindowFocus: false,
                        retry: 1,
                    },
                },
            })
    );

    return (
        <GoogleOAuthProvider clientId="73639002742-16pgttjf2vtjbdpf2a3ds3965rv84qf9.apps.googleusercontent.com">
            <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
        </GoogleOAuthProvider>
    );
}
