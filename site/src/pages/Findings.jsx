import Chart from '../components/Chart.jsx';
import Footer from '../components/Footer.jsx';
import { Play, Mask, Hl } from '../components/Reveal.jsx';
import { useTitle } from '../lib/useTitle.js';
import * as C from './findingsCharts.js';

function ChartBlock({ title, sub, subId, kind, options, id }) {
  return (
    <div className="chart-wrap fade-up">
      <p className="chart-title">{title}</p>
      <p className="chart-sub" id={subId}>{sub}</p>
      <Chart kind={kind} options={options} id={id} />
    </div>
  );
}

const JUMPS = [['gap', 'The gap'], ['each', 'One law at a time'], ['who', 'Who'], ['exception', 'The exception'],
  ['salt', 'Grain of salt'], ['politics', 'Red and blue'], ['statehouses', 'Statehouses'], ['everything', 'Everything else']];

export default function Findings() {
  useTitle('SleepGap', 'What a decade of CDC sleep data and state laws show about workers’ sleep.');
  return (
    <>
      <main>
        {/* head + 01 */}
        <section className="band band-paper" aria-labelledby="page-title">
          <img src="/img/1.webp" alt="" className="section-moon" style={{ right: 40, top: 50, width: 170, height: 140 }} />
          <Play mode="load" className="col-paper page-head">
            <h1 className="section-heading" id="page-title">
              <Mask>What does</Mask>{' '}<Mask>the data say?</Mask>
            </h1>
            <p className="page-intro fade-up">Eight things we found, from workers’ sleep to what statehouses pass.</p>
            <nav className="jump-nav fade-up" aria-label="Sections on this page">
              {JUMPS.map(([id, label]) => <a key={id} href={`#${id}`}>{label}</a>)}
            </nav>
          </Play>

          <Play className="col-paper f-section" id="gap" style={{ paddingTop: 20 }}>
            <div className="draw-rule" />
            <p className="kicker" style={{ marginTop: 24 }}>01 · the gap</p>
            <p className="statement">Workers slept less everywhere, but <Hl>the drop was twice as big</Hl> <Hl>where labor protections are thin.</Hl></p>
            <div className="callouts fade-up">
              <div><div className="callout-num" style={{ color: 'var(--c-none)' }}>+3.2 pts</div><div className="callout-label"><span className="key" style={{ background: 'var(--c-none)' }} />No protections (18 states)</div></div>
              <div><div className="callout-num" style={{ color: 'var(--c-strong)' }}>+1.5 pts</div><div className="callout-label"><span className="key" style={{ background: 'var(--c-strong)' }} />3–4 protections (14 states)</div></div>
            </div>
            <ChartBlock title="Share of wage workers sleeping under 7 hours" sub="adjusted for age, sex, race, education and income · states grouped by protections in 2022" kind="line" options={C.gap} id="c-gap" />
            <p className="f-note">The four protections: paid sick leave, paid family leave, a minimum wage at least $1 above the federal $7.25, and no right-to-work law.</p>
            <p className="f-small">Change compares the average of 2013 and 2014 with 2022. The CDC didn’t ask about sleep in 2015, 2017, 2019 or 2021, so the lines skip those years.</p>
          </Play>
        </section>

        {/* 02 */}
        <Play as="section" className="band band-dark f-section" id="each">
          <img src="/img/2.webp" alt="" className="section-moon" />
          <div className="col-dark">
            <p className="kicker">02 · one law at a time</p>
            <p className="statement">Within a state, each added protection went with <Hl>about 0.8 points less</Hl> short sleep for workers.</p>
            <ChartBlock title="Change in short sleep for each added protection" sub="same state, over time · dots = estimate, lines = 95% range" kind="dots" options={C.each} id="c-each" />
            <p className="f-note">Retirees are our check group. They mostly don’t work, so labor laws shouldn’t touch their sleep, and their change is smaller and could be chance. That points to work as the link.</p>
            <p className="f-small">Paid sick leave on its own showed the largest link: −1.5 points for wage workers.</p>
          </div>
        </Play>

        {/* 03 */}
        <Play as="section" className="band band-paper f-section" id="who">
          <img src="/img/3.webp" alt="" className="section-moon" />
          <div className="col-paper">
            <p className="kicker">03 · who</p>
            <p className="statement">The link is strongest for workers with <Hl>the least cushion.</Hl></p>
            <ChartBlock title="Change in short sleep for each added protection, by type of worker" sub="wage workers only · dots = estimate, lines = 95% range · white = average of all wage workers (−0.89)" kind="dots" options={C.who} id="c-who" />
            <p className="f-note">On average, each added protection goes with <strong>0.89 points</strong> less short sleep among wage workers (the white dot). Uninsured (−2.3) and Hispanic (−1.6) workers sit well left of that; most other groups are close to it. Black workers (orange) are the exception: their range crosses 0, so we can’t tell their link apart from none.</p>
          </div>
        </Play>

        {/* 04 */}
        <Play as="section" className="band band-dark f-section" id="exception">
          <div className="col-dark">
            <p className="kicker">04 · the exception</p>
            <p className="statement">For Black workers, <Hl>no gap opened up.</Hl></p>
            <ChartBlock title="How much short sleep rose among wage workers" sub="change from 2013–14 to 2018–22, by state group" kind="bars" options={C.exception} id="c-exception" />
            <p className="f-note">Black workers’ short sleep rose about the same in both kinds of states. Research on sleep equity ties Black Americans’ shorter sleep to stress and discrimination, which these four laws don’t address.</p>
          </div>
        </Play>

        {/* 05 */}
        <Play as="section" className="band band-paper f-section" id="salt">
          <img src="/img/4.webp" alt="" className="section-moon" />
          <div className="col-paper">
            <p className="kicker">05 · grain of salt</p>
            <p className="statement">This is <Hl>a link, not proof.</Hl></p>
            <ul className="caveat-list">
              <li className="fade-up"><span className="mono">01</span><span>In some states, short sleep was already falling one or two surveys <em>before</em> their laws started.</span></li>
              <li className="fade-up"><span className="mono">02</span><span>If each state gets its own long-run trend, the link disappears.</span></li>
              <li className="fade-up"><span className="mono">03</span><span>2020 was odd: short sleep dipped, most in high-protection states, maybe from remote work. The gap was already there in 2018, though.</span></li>
              <li className="fade-up"><span className="mono">04</span><span>States that pass labor laws differ in many other ways. We can’t rule all of them out.</span></li>
            </ul>
          </div>
        </Play>

        {/* 06 */}
        <Play as="section" className="band band-dark f-section" id="politics">
          <img src="/img/1.webp" alt="" className="section-moon" />
          <div className="col-dark">
            <p className="kicker">06 · red and blue</p>
            <p className="statement">Worker sleep got worse <Hl>fastest in redder states.</Hl></p>
            <ChartBlock title="Each dot is a state" subId="r-note" sub={`dashed line = overall trend · correlation r = +${C.politicsR.toFixed(2)}`} kind="scatter" options={C.politics} id="c-politics" />
            <p className="f-note">How a state votes barely predicts how much its people sleep overall. It does predict which way worker sleep moved: South Dakota (+6.9), Tennessee (+6.4) and Kansas (+5.4) got worse, while Massachusetts (−1.6) improved.</p>
            <p className="f-small">Republican share of the two-party vote in 2024 (MIT Election Lab). Blue = under 45%, Purple = 45–55%, Red = over 55%. Using 2020 instead gives the same link (r = +0.52). Elsewhere on this site, Blue, Purple and Red use the 2020 vote.</p>
          </div>
        </Play>

        {/* 07 */}
        <Play as="section" className="band band-paper f-section" id="statehouses">
          <img src="/img/3.webp" alt="" className="section-moon" />
          <div className="col-paper">
            <p className="kicker">07 · statehouses</p>
            <p className="statement">Blue states treat sleep as <Hl>a work issue.</Hl> Red states treat it as <Hl>a clock issue.</Hl></p>
            <ChartBlock title="Sleep bills, per 10,000 bills introduced" sub="1,104 state bills about sleep, 2011–2023" kind="bars" options={C.per10k} id="c-per10k" />
            <div className="two-col">
              <ChartBlock title="Work-hour laws actually passed" sub="101 hand-checked sleep laws" kind="bars" options={C.workdir} id="c-workdir" />
              <ChartBlock title="Daylight saving bills each year" sub="all states" kind="bars" options={C.dst} id="c-dst" />
            </div>
            <p className="f-note">Most daylight saving laws say “permanent daylight time, if Congress allows.” Sleep doctors (the <a href="https://doi.org/10.5664/jcsm.8780" target="_blank" rel="noopener noreferrer">AASM</a>) recommend permanent <em>standard</em> time instead.</p>
            <p className="kicker" style={{ marginTop: 40 }}>a few real examples</p>
            <ul className="bill-list" id="bill-examples">
              {C.billExamples.map(b => (
                <li key={b.state + b.bill_number}>
                  <span className="mono">{b.state} {b.bill_number} · {b.year}<br />{b.work_direction === 'protects' ? 'protects' : 'loosens'}</span>
                  <a href={b.url} target="_blank" rel="noopener noreferrer">{b.shortTitle}</a>
                </li>
              ))}
            </ul>
          </div>
        </Play>

        {/* 08 */}
        <Play as="section" className="band band-dark f-section" id="everything">
          <div className="col-dark">
            <p className="kicker">08 · everything else</p>
            <p className="statement">Of 261,372 enacted bills, red states pass more <Hl>tax and budget</Hl> laws; blue states more on <Hl>labor, housing and families.</Hl></p>
            <ChartBlock title="Share of each state’s enacted bills, by topic" sub="average state, 2011–2023 · topics sorted by a machine-learning model" kind="bars" options={C.topics} id="c-topics" />
            <p className="f-note">No topic’s share predicted a state’s sleep changes. The mix of laws differs by party; on its own it doesn’t explain sleep.</p>
          </div>
        </Play>
      </main>
      <Footer next="/methodology" nextLabel="How we did it" />
    </>
  );
}
