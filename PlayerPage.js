const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const WS_BASE = API_BASE.replace(/^http/, 'ws');

export const API = {
  base: API_BASE,
  ws: WS_BASE,
  register: `${API_BASE}/api/register`,
  gameState: `${API_BASE}/api/game-state`,
  leaderboard: `${API_BASE}/api/leaderboard`,
  exportResults: `${API_BASE}/api/export-results`,
  wsPlayer: (userId) => `${WS_BASE}/ws/player/${userId}`,
  wsDisplay: `${WS_BASE}/ws/display`,
  wsAdmin: `${WS_BASE}/ws/admin`,
};
