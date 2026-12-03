/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        vibe: {
          navy: '#080b18',
          surface: '#11162a',
          card: '#161c36',
          border: '#252d4d',
          violet: '#7c3aed',
          indigo: '#6366f1',
          cyan: '#06b6d4',
          electric: '#3b82f6',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        display: ['Space Grotesk', 'Inter', 'sans-serif'],
      },
      boxShadow: {
        glow: '0 0 24px -4px rgba(124, 58, 237, 0.35)',
        'glow-sm': '0 0 12px -2px rgba(99, 102, 241, 0.28)',
      },
    },
  },
  plugins: [],
};
