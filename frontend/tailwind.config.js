/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: '#0B1121', // Dark navy background
        surface: '#151F32',
        primary: '#6366F1',    // Indigo/purple accent
        secondary: '#38BDF8',  // Light blue accent
        success: '#22C55E',
        error: '#EF4444',
      }
    },
  },
  plugins: [],
}
