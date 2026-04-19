import React, { useState } from 'react';
import HitLogo from './HitLogo';

// Passwords — change these to whatever you want
export const PASSWORDS = {
  admin: '192006',
  display: '192006',
};

const STORAGE_KEYS = {
  admin: 'hit_admin_auth',
  display: 'hit_display_auth',
};

export function useAuth(role) {
  const key = STORAGE_KEYS[role];
  const [authed, setAuthed] = useState(() => sessionStorage.getItem(key) === 'true');

  function grant() {
    sessionStorage.setItem(key, 'true');
    setAuthed(true);
  }

  return { authed, grant };
}

export default function PasswordGate({ role, children }) {
  const { authed, grant } = useAuth(role);
  const [input, setInput] = useState('');
  const [error, setError] = useState('');
  const [shake, setShake] = useState(false);

  if (authed) return children;

  const labels = {
    admin: { title: 'Admin Panel', icon: '⚙️', hint: 'Enter admin password' },
    display: { title: 'Display Screen', icon: '📺', hint: 'Enter display password' },
  };
  const { title, icon, hint } = labels[role];

  function handleSubmit(e) {
    e.preventDefault();
    if (input === PASSWORDS[role]) {
      grant();
    } else {
      setError('Incorrect password');
      setShake(true);
      setInput('');
      setTimeout(() => setShake(false), 500);
    }
  }

  return (
    <div style={{
      minHeight: '100vh', display: 'flex', flexDirection: 'column',
      alignItems: 'center', justifyContent: 'center',
      padding: '24px 16px', position: 'relative', zIndex: 1,
    }}>
      {/* Background orbs */}
      <div style={{ position: 'fixed', top: '-20%', right: '-10%', width: 400, height: 400, borderRadius: '50%', background: 'radial-gradient(circle, rgba(26,70,212,0.25) 0%, transparent 70%)', pointerEvents: 'none' }} />
      <div style={{ position: 'fixed', bottom: '-10%', left: '-10%', width: 300, height: 300, borderRadius: '50%', background: 'radial-gradient(circle, rgba(0,212,255,0.1) 0%, transparent 70%)', pointerEvents: 'none' }} />

      <div style={{
        width: '100%', maxWidth: 400,
        background: 'rgba(10,21,80,0.85)',
        backdropFilter: 'blur(20px)',
        border: '1px solid rgba(255,255,255,0.1)',
        borderRadius: 24, padding: '36px 28px',
        boxShadow: '0 24px 60px rgba(0,0,0,0.5)',
        animation: shake ? 'wrong-shake 0.4s ease' : 'fadeIn 0.5s ease',
      }}>
        <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 28 }}>
          <HitLogo size={48} />
        </div>

        <div style={{ textAlign: 'center', marginBottom: 28 }}>
          <div style={{ fontSize: 36, marginBottom: 10 }}>{icon}</div>
          <h2 style={{ fontSize: 22, fontWeight: 900, marginBottom: 6 }}>{title}</h2>
          <p style={{ color: 'rgba(255,255,255,0.45)', fontSize: 14 }}>{hint}</p>
        </div>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          <div>
            <label style={{ display: 'block', fontSize: 11, fontWeight: 700, letterSpacing: '0.1em', color: 'var(--accent)', marginBottom: 8, textTransform: 'uppercase' }}>
              Password
            </label>
            <input
              type="password"
              value={input}
              onChange={e => { setInput(e.target.value); setError(''); }}
              placeholder="Enter password..."
              autoFocus
              style={{
                width: '100%', padding: '13px 16px',
                background: 'rgba(255,255,255,0.06)',
                border: `1px solid ${error ? 'rgba(255,71,87,0.5)' : 'rgba(255,255,255,0.12)'}`,
                borderRadius: 12, color: 'white', fontSize: 16,
                outline: 'none', fontFamily: "'Exo 2', sans-serif",
                letterSpacing: '0.1em',
              }}
              onFocus={e => !error && (e.target.style.borderColor = 'var(--accent)')}
              onBlur={e => !error && (e.target.style.borderColor = 'rgba(255,255,255,0.12)')}
            />
          </div>

          {error && (
            <div style={{ background: 'rgba(255,71,87,0.1)', border: '1px solid rgba(255,71,87,0.3)', borderRadius: 8, padding: '9px 14px', color: '#ff4757', fontSize: 13, fontWeight: 600 }}>
              🔒 {error}
            </div>
          )}

          <button
            type="submit"
            style={{
              padding: '14px', background: 'linear-gradient(135deg, #1a46d4 0%, #00d4ff 100%)',
              color: 'white', fontWeight: 800, fontSize: 16,
              borderRadius: 12, letterSpacing: '0.05em',
              boxShadow: '0 8px 24px rgba(26,70,212,0.4)',
              transition: 'transform 0.2s',
            }}
            onMouseEnter={e => e.target.style.transform = 'translateY(-2px)'}
            onMouseLeave={e => e.target.style.transform = 'translateY(0)'}
          >
            Unlock Access 🔓
          </button>
        </form>
      </div>

      <p style={{ marginTop: 20, color: 'rgba(255,255,255,0.15)', fontSize: 12 }}>
        © 2024 HIT Academy • Live Quiz System
      </p>
    </div>
  );
}
