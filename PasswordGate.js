import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import RegisterPage from './pages/RegisterPage';
import PlayerPage from './pages/PlayerPage';
import AdminPage from './pages/AdminPage';
import DisplayPage from './pages/DisplayPage';
import WinnerPage from './pages/WinnerPage';
import PasswordGate from './components/PasswordGate';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<RegisterPage />} />
        <Route path="/play/:userId" element={<PlayerPage />} />
        <Route path="/admin" element={
          <PasswordGate role="admin">
            <AdminPage />
          </PasswordGate>
        } />
        <Route path="/display" element={
          <PasswordGate role="display">
            <DisplayPage />
          </PasswordGate>
        } />
        <Route path="/winner" element={<WinnerPage />} />
      </Routes>
    </BrowserRouter>
  );
}
