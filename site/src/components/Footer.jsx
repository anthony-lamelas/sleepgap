import { Link } from 'react-router-dom';
import { usePlay } from '../lib/reveal.js';
import { Mask } from './Reveal.jsx';

const LINKS = [['/', 'Home'], ['/findings', 'Findings'], ['/methodology', 'Methodology'], ['/glossary', 'Glossary'], ['/sources', 'Sources'], ['/chat', 'Chat']];

export default function Footer({ next, nextLabel }) {
  const ref = usePlay('scroll');
  return (
    <footer className="band band-paper site-footer" ref={ref}>
      <div className="col-dark footer-inner">
        <img src="/img/4.webp" alt="" className="footer-moon" />
        <p className="next-label">next</p>
        <Link to={next} className="next-link"><Mask>{nextLabel}</Mask> <span className="arrow" aria-hidden="true">→</span></Link>
        <div className="footer-bottom">
          <nav className="footer-links" aria-label="Footer">
            {LINKS.map(([to, label]) => <Link key={to} to={to}>{label}</Link>)}
          </nav>
          <span className="footer-meta">SleepGap · NYU · CAMS-UA 170 While You Were Sleeping · Fall 2026</span>
        </div>
      </div>
    </footer>
  );
}
