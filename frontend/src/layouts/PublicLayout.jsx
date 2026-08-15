import React from 'react';
import { Sparkles } from 'lucide-react';
import { Link } from 'react-router-dom';
import TopBar from '../components/TopBar';

export default function PublicLayout({ children }) {
  return (
    <div 
      className="min-h-screen flex flex-col transition-colors duration-300 relative"
      style={{
        backgroundColor: 'var(--color-bg)',
        color: 'var(--color-text)'
      }}
    >
      <TopBar />

      {/* Top Navbar */}
      <header className="px-6 py-4 flex items-center justify-between border-b" style={{ borderColor: 'var(--color-border)' }}>
        <Link to="/" className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-emerald-600 to-teal-500 flex items-center justify-center shadow-lg shadow-emerald-600/30">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          <span className="font-extrabold text-xl tracking-tight" style={{ color: 'var(--color-text)' }}>
            Sahaayak
          </span>
        </Link>
        <div className="flex items-center gap-3 pr-14">
          <Link 
            to="/login" 
            className="text-sm font-semibold hover:text-emerald-500 transition-colors"
            style={{ color: 'var(--color-text-muted)' }}
          >
            Login
          </Link>
          <Link 
            to="/register" 
            className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-bold transition-all shadow-md shadow-emerald-600/20"
          >
            Get Started
          </Link>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 flex items-center justify-center px-4 py-10">
        {children}
      </main>

      <footer className="text-center text-xs py-4" style={{ color: 'var(--color-text-muted)' }}>
        © 2026 Sahaayak AI Literacy Platform
      </footer>
    </div>
  );
}
