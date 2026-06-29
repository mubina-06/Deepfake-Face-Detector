export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        bg:      '#0B0F1A',
        card:    'rgba(255,255,255,0.05)',
        neon:    '#00F5FF',
        purple:  '#8B5CF6',
        success: '#22C55E',
        danger:  '#EF4444',
      },
      fontFamily: { sans: ['Inter', 'sans-serif'] },
      boxShadow: {
        neon:   '0 0 20px rgba(0,245,255,0.3)',
        purple: '0 0 20px rgba(139,92,246,0.3)',
        card:   '0 8px 32px rgba(0,0,0,0.4)',
      },
    },
  },
  plugins: [],
}
