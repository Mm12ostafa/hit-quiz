:root {
  --blue-900: #050b2e;
  --blue-800: #0a1550;
  --blue-700: #0d1f7a;
  --blue-600: #1232a8;
  --blue-500: #1a46d4;
  --blue-400: #2f62f5;
  --blue-300: #5b87ff;
  --blue-200: #93b4ff;
  --blue-100: #ccdaff;
  --accent: #00d4ff;
  --accent2: #ff6b35;
  --gold: #ffd700;
  --silver: #c0c0c0;
  --bronze: #cd7f32;
  --green: #00ff88;
  --red: #ff4757;
  --white: #ffffff;
  --text-muted: rgba(255,255,255,0.55);
  --radius: 16px;
  --radius-sm: 8px;
  --shadow: 0 8px 32px rgba(0,0,0,0.4);
  --shadow-glow: 0 0 30px rgba(26,70,212,0.5);
}

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
  -webkit-tap-highlight-color: transparent;
}

html, body {
  width: 100%;
  height: 100%;
  overflow-x: hidden;
  background: var(--blue-900);
  color: var(--white);
  font-family: 'Exo 2', sans-serif;
  -webkit-font-smoothing: antialiased;
}

#root {
  min-height: 100vh;
  background: radial-gradient(ellipse at 20% 20%, #1232a8 0%, transparent 50%),
              radial-gradient(ellipse at 80% 80%, #050b2e 0%, transparent 50%),
              var(--blue-900);
}

button {
  font-family: 'Exo 2', sans-serif;
  cursor: pointer;
  border: none;
  outline: none;
}

input {
  font-family: 'Exo 2', sans-serif;
}

/* Noise texture overlay */
#root::before {
  content: '';
  position: fixed;
  inset: 0;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.03'/%3E%3C/svg%3E");
  pointer-events: none;
  z-index: 0;
}

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--blue-500); border-radius: 4px; }

/* Animations */
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes pulse-glow {
  0%, 100% { box-shadow: 0 0 20px rgba(0,212,255,0.3); }
  50% { box-shadow: 0 0 40px rgba(0,212,255,0.7); }
}

@keyframes countdown-ring {
  from { stroke-dashoffset: 0; }
  to { stroke-dashoffset: 283; }
}

@keyframes rank-drop {
  0% { transform: translateY(-20px); opacity: 0; }
  100% { transform: translateY(0); opacity: 1; }
}

@keyframes score-pop {
  0% { transform: scale(1); }
  50% { transform: scale(1.3); color: var(--green); }
  100% { transform: scale(1); }
}

@keyframes wrong-shake {
  0%, 100% { transform: translateX(0); }
  20% { transform: translateX(-10px); }
  40% { transform: translateX(10px); }
  60% { transform: translateX(-10px); }
  80% { transform: translateX(10px); }
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@keyframes winner-entrance {
  0% { transform: scale(0) rotate(-10deg); opacity: 0; }
  60% { transform: scale(1.1) rotate(2deg); opacity: 1; }
  100% { transform: scale(1) rotate(0); opacity: 1; }
}
