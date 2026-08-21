/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,ts}'],
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: '#007AFF',
          hover: '#0062CC',
          light: 'rgba(0,122,255,.1)',
        },
        surface: '#FFFFFF',
        page: '#F5F5F7',
        line: '#E5E5EA',
        t1: '#1D1D1F',
        t2: '#6E6E73',
        t3: '#AEAEB2',
        ok: '#34C759',
        warn: '#FF9500',
        err: '#FF3B30',
        q: '#3B82F6',
        a: '#10B981',
      },
      borderRadius: {
        btn: '8px',
        card: '12px',
        tag: '6px',
      },
      boxShadow: {
        none: 'none',
      },
    },
  },
  plugins: [],
}
