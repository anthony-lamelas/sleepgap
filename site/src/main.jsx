import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import App from './App.jsx';
import '@fontsource/arimo/400.css';
import '@fontsource/arimo/700.css';
import '@fontsource/roboto-mono/400.css';
import './styles.css';

// We manage scroll position on page changes ourselves (see ScrollManager in App.jsx).
if ('scrollRestoration' in window.history) window.history.scrollRestoration = 'manual';

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
);
