import React from 'react';

export default function HitLogo({ size = 48, className = '' }) {
  return (
    <div className={`hit-logo ${className}`} style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
      <img 
        src="/hit-logo.png" 
        alt="HIT Logo" 
        style={{ 
          height: size, 
          width: 'auto', 
          objectFit: 'contain', 
          backgroundColor: 'transparent' 
        }} 
      />
      <div>
        <div style={{ fontSize: size * 0.32, fontWeight: 800, letterSpacing: '0.05em', lineHeight: 1.1 }}>
          HIT ACADEMY
        </div>
        <div style={{ fontSize: size * 0.22, color: 'rgba(255,255,255,0.6)', letterSpacing: '0.15em', fontWeight: 600 }}>
          LIVE QUIZ
        </div>
      </div>
    </div>
  );
}
