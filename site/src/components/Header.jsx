import { Link, NavLink } from 'react-router-dom';
import { useTheme } from '../lib/theme.js';

const NAV = [
  ['/', 'Home', ','],
  ['/findings', 'Findings', ','],
  ['/methodology', 'Methodology', ','],
  ['/glossary', 'Glossary', ','],
  ['/sources', 'Sources', ''],
];

export default function Header() {
  const [theme, toggle] = useTheme();
  return (
    <header className="site-header" id="top">
      <Link to="/" className="site-title">SleepGap</Link>
      <nav className="site-nav" aria-label="Primary navigation">
        {NAV.map(([to, word, comma]) => (
          <NavLink key={to} to={to} end={to === '/'} className="nav-item"><span className="nav-word">{word}</span>{comma}</NavLink>
        ))}
        <NavLink to="/chat" className="nav-item nav-chat"><span className="nav-word">Chat</span></NavLink>
        <button type="button" className="theme-toggle" onClick={toggle}
          aria-label={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}>
          <svg className="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z" /></svg>
          <svg className="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" /></svg>
        </button>
      </nav>
    </header>
  );
}

