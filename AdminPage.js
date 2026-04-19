import React, { useEffect, useRef, useState } from 'react';

const MEDAL = { 1: '🥇', 2: '🥈', 3: '🥉' };

function LeaderboardRow({ entry, animate }) {
  const colors = {
    1: 'linear-gradient(90deg, rgba(255,215,0,0.18) 0%, transparent 100%)',
    2: 'linear-gradient(90deg, rgba(192,192,192,0.12) 0%, transparent 100%)',
    3: 'linear-gradient(90deg, rgba(205,127,50,0.12) 0%, transparent 100%)',
  };

  return (
    <div
      key={entry.id}
      style={{
        display: 'flex', alignItems: 'center', gap: 12,
        padding: '12px 16px',
        borderRadius: 12,
        background: colors[entry.rank] || 'rgba(255,255,255,0.04)',
        border: `1px solid rgba(255,255,255,${entry.rank <= 3 ? '0.15' : '0.06'})`,
        animation: animate ? 'rank-drop 0.4s ease' : 'none',
        transition: 'all 0.3s',
      }}
    >
      {/* Rank */}
      <div style={{
        width: 32, textAlign: 'center',
        fontSize: entry.rank <= 3 ? 20 : 14,
        fontWeight: 800,
        color: entry.rank === 1 ? '#ffd700' : entry.rank === 2 ? '#c0c0c0' : entry.rank === 3 ? '#cd7f32' : 'rgba(255,255,255,0.4)',
      }}>
        {MEDAL[entry.rank] || `#${entry.rank}`}
      </div>

      {/* Avatar */}
      <div style={{
        width: 36, height: 36, borderRadius: '50%',
        background: `hsl(${(entry.name.charCodeAt(0) * 37) % 360}, 60%, 50%)`,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontWeight: 800, fontSize: 14, flexShrink: 0,
      }}>
        {entry.name.charAt(0).toUpperCase()}
      </div>

      {/* Name */}
      <div style={{ flex: 1, fontWeight: 600, fontSize: 15, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
        {entry.name}
      </div>

      {/* Score */}
      <div style={{
        fontFamily: "'JetBrains Mono', monospace",
        fontWeight: 700,
        fontSize: 16,
        color: entry.rank === 1 ? '#ffd700' : 'var(--accent)',
      }}>
        {entry.score.toLocaleString()}
      </div>
    </div>
  );
}

export default function Leaderboard({ entries = [], title = 'Leaderboard', compact = false }) {
  const prevEntries = useRef([]);
  const [animated, setAnimated] = useState({});

  useEffect(() => {
    const newAnimated = {};
    entries.forEach((e) => {
      const prev = prevEntries.current.find((p) => p.id === e.id);
      if (prev && prev.rank !== e.rank) {
        newAnimated[e.id] = true;
      }
    });
    setAnimated(newAnimated);
    prevEntries.current = entries;
    const t = setTimeout(() => setAnimated({}), 500);
    return () => clearTimeout(t);
  }, [entries]);

  return (
    <div>
      {title && (
        <div style={{
          fontSize: compact ? 14 : 12,
          fontWeight: 700,
          letterSpacing: '0.15em',
          color: 'var(--accent)',
          textTransform: 'uppercase',
          marginBottom: 12,
        }}>
          {title}
        </div>
      )}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
        {entries.length === 0 ? (
          <div style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '24px 0', fontSize: 14 }}>
            No players yet
          </div>
        ) : (
          entries.map((e) => (
            <LeaderboardRow key={e.id} entry={e} animate={!!animated[e.id]} />
          ))
        )}
      </div>
    </div>
  );
}
