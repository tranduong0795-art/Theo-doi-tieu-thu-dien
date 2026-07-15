import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState } from 'react';
import { Dashboard } from './pages/Dashboard';
import { TemperatureTool } from './pages/TemperatureTool';
import './index.css';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

function App() {
  const [activeTab, setActiveTab] = useState<'dashboard' | 'temperature'>('dashboard');

  return (
    <QueryClientProvider client={queryClient}>
      <div className="app-container">
        {/* Navigation Sidebar / Topbar */}
        <nav className="main-nav no-print">
          <div className="nav-logo">⚡ EVN POP</div>
          <div className="nav-links">
            <button 
              className={`nav-btn ${activeTab === 'dashboard' ? 'active' : ''}`}
              onClick={() => setActiveTab('dashboard')}
            >
              📊 Dashboard
            </button>
            <button 
              className={`nav-btn ${activeTab === 'temperature' ? 'active' : ''}`}
              onClick={() => setActiveTab('temperature')}
            >
              🌡️ Công cụ Nhiệt độ
            </button>
          </div>
        </nav>

        {/* Main Content */}
        <main className="main-content">
          {activeTab === 'dashboard' && <Dashboard />}
          {activeTab === 'temperature' && <TemperatureTool />}
        </main>
      </div>
    </QueryClientProvider>
  );
}

export default App;
