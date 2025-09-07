import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { AppProvider } from './contexts/AppContext';
import Layout from './components/Layout/Layout';
import AuthPage from './pages/AuthPage';
import Dashboard from './pages/Dashboard';
import LoadingSpinner from './components/UI/LoadingSpinner';
import './App.css';

// Protected Route Component
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuth();
  
  if (isLoading) {
    return (
      <div className="h-screen flex items-center justify-center bg-slate-900">
        <div className="text-center">
          <LoadingSpinner size="large" />
          <p className="text-slate-400 mt-4">Loading Project Overdrive...</p>
        </div>
      </div>
    );
  }
  
  return isAuthenticated ? children : <Navigate to="/auth" replace />;
};

// Public Route Component (redirect if authenticated)
const PublicRoute = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuth();
  
  if (isLoading) {
    return (
      <div className="h-screen flex items-center justify-center bg-slate-900">
        <div className="text-center">
          <LoadingSpinner size="large" />
          <p className="text-slate-400 mt-4">Loading Project Overdrive...</p>
        </div>
      </div>
    );
  }
  
  return isAuthenticated ? <Navigate to="/" replace /> : children;
};

// Main App Routes
const AppRoutes = () => {
  return (
    <Routes>
      {/* Public routes */}
      <Route 
        path="/auth" 
        element={
          <PublicRoute>
            <AuthPage />
          </PublicRoute>
        } 
      />
      
      {/* Protected routes */}
      <Route
        path="/*"
        element={
          <ProtectedRoute>
            <Layout>
              <Routes>
                <Route index element={<Dashboard />} />
                <Route path="/dashboard" element={<Dashboard />} />
                
                {/* Placeholder routes for future pages */}
                <Route 
                  path="/content" 
                  element={
                    <div className="text-center py-20">
                      <h2 className="text-2xl font-bold text-slate-900 dark:text-slate-100 mb-4">
                        🎬 Content Hub Coming Soon!
                      </h2>
                      <p className="text-slate-600 dark:text-slate-400">
                        Advanced content management features are being crafted...
                      </p>
                    </div>
                  } 
                />
                
                <Route 
                  path="/analytics" 
                  element={
                    <div className="text-center py-20">
                      <h2 className="text-2xl font-bold text-slate-900 dark:text-slate-100 mb-4">
                        📊 Analytics Dashboard Coming Soon!
                      </h2>
                      <p className="text-slate-600 dark:text-slate-400">
                        Advanced analytics and insights are being developed...
                      </p>
                    </div>
                  } 
                />
                
                <Route 
                  path="/ai-studio" 
                  element={
                    <div className="text-center py-20">
                      <h2 className="text-2xl font-bold text-slate-900 dark:text-slate-100 mb-4">
                        🧠 AI Studio Coming Soon!
                      </h2>
                      <p className="text-slate-600 dark:text-slate-400">
                        AI-powered content generation and optimization tools are in development...
                      </p>
                    </div>
                  } 
                />
                
                <Route 
                  path="/planning" 
                  element={
                    <div className="text-center py-20">
                      <h2 className="text-2xl font-bold text-slate-900 dark:text-slate-100 mb-4">
                        🎯 Planning Suite Coming Soon!
                      </h2>
                      <p className="text-slate-600 dark:text-slate-400">
                        Advanced planning and scheduling tools are being built...
                      </p>
                    </div>
                  } 
                />
                
                <Route 
                  path="/calendar" 
                  element={
                    <div className="text-center py-20">
                      <h2 className="text-2xl font-bold text-slate-900 dark:text-slate-100 mb-4">
                        📅 Calendar View Coming Soon!
                      </h2>
                      <p className="text-slate-600 dark:text-slate-400">
                        Interactive calendar with drag-and-drop scheduling is coming...
                      </p>
                    </div>
                  } 
                />
                
                <Route 
                  path="/settings" 
                  element={
                    <div className="text-center py-20">
                      <h2 className="text-2xl font-bold text-slate-900 dark:text-slate-100 mb-4">
                        ⚙️ Settings Panel Coming Soon!
                      </h2>
                      <p className="text-slate-600 dark:text-slate-400">
                        Customization and preference settings are being developed...
                      </p>
                    </div>
                  } 
                />
                
                {/* Fallback route */}
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </Layout>
          </ProtectedRoute>
        }
      />
    </Routes>
  );
};

// Main App Component
function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <AuthProvider>
          <AppProvider>
            <AppRoutes />
          </AppProvider>
        </AuthProvider>
      </BrowserRouter>
    </div>
  );
}

export default App;