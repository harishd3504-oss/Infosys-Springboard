/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#f0fdf4',
          100: '#dcfce7',
          500: '#10b981',
          600: '#059669',
          700: '#047857',
        },
        claude: {
          bg: '#fbfad',
          card: '#ffffff',
          darkBg: '#141416',
          darkCard: '#1f1f23',
          border: '#e5e7eb',
          darkBorder: '#2e2e32',
          primary: '#2b2b2b'
        }
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
