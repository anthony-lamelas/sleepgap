import { useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { Play, Mask, Hl } from '../components/Reveal.jsx';
import { useTitle } from '../lib/useTitle.js';

export default function Home() {
  useTitle('SleepGap — Does state policy affect sleep?', 'A class project for NYU CAMS-UA 170: does the state you work in shape how much you sleep?');
  const moon = useRef(null);
  useEffect(() => {
    const raf = requestAnimationFrame(() => moon.current?.classList.add('is-visible'));
    return () => cancelAnimationFrame(raf);
  }, []);
  return (
    <main>
      <Play as="section" mode="load" className="band home-hero" aria-label="Introduction">
        <img ref={moon} src="/img/0.webp" alt="Hand-drawn sleeping crescent moon with closed eyes, a broad smile, and a tiny floating z" className="home-moon" width="650" height="500" />

        <div className="home-top">
          <h1 className="hero-headline">
            <Mask delay="120"><Hl delay="520">Does state policy</Hl></Mask>
            {' '}
            <Mask delay="240"><Hl delay="700">affect sleep?</Hl></Mask>
          </h1>
          <p className="hero-intro fade-up" data-delay="1100">We matched a decade of CDC sleep surveys with each state’s labor laws and 1.27 million state bills.</p>
        </div>

        <div />

        <div className="home-bottom">
          <div>
            <p className="home-finding fade-up" data-delay="1300">
              From 2013–14 to 2022, short sleep among wage workers rose{' '}
              <Hl delay="1700">3.2 points</Hl> in states with no labor protections, and{' '}
              <Hl delay="1900">1.5 points</Hl> in states with the most.
            </p>
            <div className="home-stats fade-up" data-delay="1500">
              <div><div className="stat-num">2.64M</div><div className="stat-label">adults surveyed</div></div>
              <div><div className="stat-num">1.27M</div><div className="stat-label">state bills</div></div>
              <div><div className="stat-num">50 + DC</div><div className="stat-label">states compared</div></div>
            </div>
          </div>
          <div className="home-actions fade-up" data-delay="1600">
            <div className="home-buttons">
              <Link to="/findings" className="pill-link pill-solid">See the findings <span className="arrow" aria-hidden="true">→</span></Link>
              <Link to="/chat" className="pill-link pill-outline">Ask the data <span className="arrow" aria-hidden="true">→</span></Link>
            </div>
            <p className="home-note">short sleep = under 7 hours a night<br />a link, not proof of cause<br />NYU · CAMS-UA 170 · While You Were Sleeping</p>
          </div>
        </div>
      </Play>
    </main>
  );
}
