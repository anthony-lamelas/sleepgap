import { useEffect } from 'react';
import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import Header from './components/Header.jsx';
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

/** New page: scroll to top, or to the #hash target (e.g. /glossary#brfss). */
function ScrollManager() {
  const { pathname, hash } = useLocation();
  useEffect(() => {
    if (!hash) { window.scrollTo(0, 0); return; }
    const el = document.getElementById(decodeURIComponent(hash.slice(1)));
    if (el) el.scrollIntoView();
  }, [pathname, hash]);
  return null;
}

export default function App() {
  return (
    <>
      <ScrollManager />
      <Header />
      <Routes>
        {PAGES.map(([path, Page]) => <Route key={path} path={path} element={<Page />} />)}
        {/* old static-site URLs */}
        <Route path="/index.html" element={<Navigate to="/" replace />} />
        {PAGES.slice(1).map(([path]) => <Route key={path + '.html'} path={path + '.html'} element={<Navigate to={path} replace />} />)}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  );
}
