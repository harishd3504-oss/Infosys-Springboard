import React from 'react';
import { Sun, Moon } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

const TopBar = () => {
  const { isDark, toggleTheme } = useTheme();

  return (
    <div className="fixed top-0 right-0 z-50 p-3">
      <button
        onClick={toggleTheme}
        title={isDark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
        className="flex items-center gap-2 px-3 py-2 rounded-xl border transition-all duration-300 shadow-md text-sm font-medium"
        style={{
          backgroundColor: 'var(--color-surface)',
          borderColor: 'var(--color-border)',
          color: 'var(--color-text)',
        }}
      >
        {isDark ? (
          <>
            <Sun className="w-4 h-4 text-yellow-400" />
            <span className="hidden sm:inline text-xs">Light</span>
          </>
        ) : (
          <>
            <Moon className="w-4 h-4 text-indigo-500" />
            <span className="hidden sm:inline text-xs">Dark</span>
          </>
        )}
      </button>
    </div>
  );
};

export default TopBar;
