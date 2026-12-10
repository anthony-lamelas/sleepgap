import { useLayoutEffect, useRef } from 'react';
import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import Header from './components/Header.jsx';
import ErrorBoundary from './components/ErrorBoundary.jsx';
import Home from './pages/Home.jsx';
import Findings from './pages/Findings.jsx';
import Methodology from './pages/Methodology.jsx';
import Glossary from './pages/Glossary.jsx';
import Sources from './pages/Sources.jsx';
import Chat from './pages/Chat.jsx';

export const PAGES = [
  ['/', Home], ['/findings', Findings], ['/methodology', Methodology],
  ['/glossary', Glossary], ['/sources', Sources], ['/chat', Chat],
];

/**
 * New page: jump (not smooth-scroll) to the top, or to the #hash target (e.g. /glossary#brfss), before the
 * first paint, so each page's reveal animations start fresh from the top. Same-page #links keep the
 * browser's smooth scrolling.
 */
function ScrollManager() {
  const { pathname, hash } = useLocation();
  const lastPath = useRef(null);
  useLayoutEffect(() => {
    if (lastPath.current === pathname) return;   // only the hash changed: let the browser scroll smoothly
    lastPath.current = pathname;
    let id = '';
    try { id = decodeURIComponent(hash.slice(1)); } catch { /* malformed #%… in the URL */ }
    const el = id && document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: 'instant' });
    else window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
  }, [pathname, hash]);
  return null;
}

export default function App() {
  return (
    <>
      <ScrollManager />
      <Header />
      <ErrorBoundary>
      <Routes>
        {PAGES.map(([path, Page]) => <Route key={path} path={path} element={<Page />} />)}
        {/* old static-site URLs */}
        <Route path="/index.html" element={<Navigate to="/" replace />} />
        {PAGES.slice(1).map(([path]) => <Route key={path + '.html'} path={path + '.html'} element={<Navigate to={path} replace />} />)}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
      </ErrorBoundary>
    </>
  );
}
