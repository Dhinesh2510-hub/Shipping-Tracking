import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import Settings from './pages/Settings';
import { AuthProvider } from './hooks/useAuth';

/**
 * ProtectedRoute — redirects to /login if the user is not authenticated.
 * While auth is initializing, renders nothing (avoids flicker).
 */
function ProtectedRoute({ children }) {
    // Login removed: always allow access to protected routes.
    return children;
}

function App() {
    return (
        <Router>
            <AuthProvider>
                <Routes>
                    {/* Protected Routes (login removed) */}
                    <Route
                        path="/dashboard/*"
                        element={
                            <ProtectedRoute>
                                <Dashboard />
                            </ProtectedRoute>
                        }
                    />
                    {/* Settings page */}
                    <Route
                        path="/dashboard/settings"
                        element={
                            <ProtectedRoute>
                                <Settings />
                            </ProtectedRoute>
                        }
                    />

                    {/* Fallback → go to dashboard */}
                    <Route path="/" element={<Navigate to="/dashboard" replace />} />
                    <Route path="*" element={<Navigate to="/dashboard" replace />} />
                </Routes>
            </AuthProvider>
        </Router>
    );
}

export default App;
