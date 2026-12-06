// src/main.jsx
import { createRoot } from 'react-dom/client';
import App from './App';

const container = document.getElementById('aiAssistantDiv');

if (container) {
  createRoot(container).render(<App/>);
}
