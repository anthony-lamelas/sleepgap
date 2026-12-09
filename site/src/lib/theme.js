import { useCallback, useState } from 'react';

const current = () => document.documentElement.getAttribute('data-theme') || 'light';

export function useTheme() {
  const [theme, setThemeState] = useState(current);
  const toggle = useCallback(() => {
    const t = current() === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', t);
    try { localStorage.setItem('wyws-theme', t); } catch { /* private mode */ }
    setThemeState(t);
    window.dispatchEvent(new CustomEvent('themechange', { detail: t }));
  }, []);
  return [theme, toggle];
}
