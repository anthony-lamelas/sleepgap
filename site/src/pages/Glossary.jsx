import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import Footer from '../components/Footer.jsx';
import { Mask } from '../components/Reveal.jsx';
import { usePlayAll } from '../lib/reveal.js';
import { useTitle } from '../lib/useTitle.js';
import TERMS from '../../api/_data/glossary.json';

const NAMES = Object.fromEntries(TERMS.map(t => [t.id, t.term]));
const letterOf = term => (/[a-z]/i.test(term[0]) ? term[0].toUpperCase() : '#');
const GROUPS = TERMS.reduce((acc, t) => {
  const k = letterOf(t.term);
  (acc[k] ||= []).push({ ...t, text: `${t.term} ${t.definition}`.toLowerCase() });
  return acc;
}, {});

export default function Glossary() {
  useTitle('Glossary — SleepGap', 'Every sleep, policy and statistics term used on this site, in plain words.');
  const ref = usePlayAll();
  const [query, setQuery] = useState('');
  const [searched, setSearched] = useState(false); // once searching, keep groups revealed
  const q = query.trim().toLowerCase();
  const shown = useMemo(() => TERMS.filter(t => !q || `${t.term} ${t.definition}`.toLowerCase().includes(q)).length, [q]);

  return (
    <>
      <main ref={ref}>
        <section className="band band-dark" aria-labelledby="page-title">
          <img src="/img/4.webp" alt="" className="section-moon" style={{ right: 100, top: 60, width: 110, height: 85 }} />
          <div className="col-dark page-head" data-play="load">
            <h1 className="section-heading" id="page-title"><Mask>Glossary</Mask></h1>
            <p className="page-intro fade-up">{TERMS.length} terms from this site, in plain words.</p>
            <div className="glossary-tools fade-up">
              <label htmlFor="g-search" className="sr-only">Search the glossary</label>
              <input id="g-search" className="glossary-search" type="search" placeholder="Search a term…" autoComplete="off"
                value={query} onChange={e => { setQuery(e.target.value); setSearched(true); }} />
              <nav className="letter-jump" aria-label="Jump to letter">
                {Object.keys(GROUPS).map(k => <a key={k} href={`#letter-${k}`}>{k}</a>)}
              </nav>
            </div>
          </div>
        </section>

        <section className="band band-dark" style={{ paddingBottom: 110 }} data-play="scroll">
          <div className="col-dark">
            {Object.entries(GROUPS).map(([k, items]) => {
              const hits = items.filter(t => !q || t.text.includes(q));
              return (
                <div key={k} className={`letter-group fade-up${searched ? ' is-visible' : ''}`} id={`letter-${k}`}
                  style={{ display: hits.length ? undefined : 'none' }}>
                  <h2 className="letter">{k}</h2>
                  <div className="glossary-table">
                    {items.map(t => (
                      <div key={t.id} className="glossary-row" id={t.id} style={{ display: !q || t.text.includes(q) ? undefined : 'none' }}>
                        <div className="glossary-term"><span>{t.term}</span></div>
                        <div className="glossary-def">
                          {t.definition}
                          {t.see && <> <span className="see">See also <a href={`#${t.see}`}>{NAMES[t.see]}</a>.</span></>}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
            <p className="empty-note" id="g-empty" style={{ display: shown ? 'none' : 'block' }}>
              No matching term. Try the <Link to="/chat" style={{ borderBottom: '1px solid currentColor' }}>chat</Link>.
            </p>
          </div>
        </section>
      </main>
      <Footer next="/sources" nextLabel="Sources" />
    </>
  );
}
