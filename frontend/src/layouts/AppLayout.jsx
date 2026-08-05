import React from 'react';
import Navbar from '../components/Navbar';
import TutorWidget from '../components/TutorWidget';

export default function AppLayout({ children }) {
  return (
    <div className="min-h-screen flex flex-col bg-[#FAF9F6] dark:bg-[#121214] transition-colors">
      <Navbar />
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>
      <TutorWidget />
      
      {/* Footer */}
      <footer className="border-t border-gray-200/80 dark:border-zinc-800 py-6 bg-white dark:bg-[#18181B] text-center text-xs text-gray-500 dark:text-gray-400">
        <div className="max-w-7xl mx-auto px-4">
          <p>© 2026 Sahaayak AI Literacy Platform. Empowering Neo-Learners with AI Personalization & Speech Technology.</p>
        </div>
      </footer>
    </div>
  );
}
