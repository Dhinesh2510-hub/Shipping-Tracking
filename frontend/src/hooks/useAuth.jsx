import React, { createContext, useContext, useState, useEffect } from 'react';
import authService from '../services/authService';

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const initAuth = async () => {
            try {
                // Try to restore session from existing token in localStorage
                let currentUser = await authService.getCurrentUser();

                // In dev mode, auto-login with the seeded admin account if no token exists.
                // This makes the app show seed data without forcing the user to log in manually.
                if (!currentUser && process.env.NODE_ENV === 'development') {
                    try {
                        await authService.login('admin@trackport.com', 'Admin@123');
                        currentUser = await authService.getCurrentUser();
                    } catch (loginErr) {
                        console.warn('Auto-login failed:', loginErr);
                    }
                }

                setUser(currentUser); // null if token is missing/expired (or auto-login failed)
            } catch (err) {
                console.error('Auth init failed', err);
                setUser(null);
            } finally {
                setLoading(false);
            }
        };
        initAuth();
    }, []);

    const login = async (email, password) => {
        // Call real backend login endpoint → stores JWT in localStorage
        await authService.login(email, password);
        // Fetch user profile after successful login
        const currentUser = await authService.getCurrentUser();
        setUser(currentUser);
        return currentUser;
    };

    const logout = () => {
        authService.logout();
        setUser(null);
    };

    return (
        <AuthContext.Provider value={{ user, loading, login, logout }}>
            {children}
        </AuthContext.Provider>
    );
};

export const useAuth = () => useContext(AuthContext);
