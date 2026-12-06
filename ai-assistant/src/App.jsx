// App.jsx
import React from 'react';
import { HashRouter, Routes, Route, Navigate } from 'react-router-dom';
import SidebarLayout from './components/SidebarLayout';
import AiAssistant from './components/AiAssistant';

export default function App() {
  return (
    <React.StrictMode>
        <HashRouter>
        <Routes>
            <Route path="/" element={<SidebarLayout />}>

            <Route index element={<Navigate to="/chat" replace />} />
            
            <Route path="chat" element={<AiAssistant name={currentUsername} />} />
            <Route path="chat/:threadId" element={<AiAssistant />} />
            </Route>
        </Routes>
        </HashRouter>
    </React.StrictMode>
  );
}