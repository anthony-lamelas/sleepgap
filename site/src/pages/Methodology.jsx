import { Link } from 'react-router-dom';
import Footer from '../components/Footer.jsx';
import { Mask, Hl } from '../components/Reveal.jsx';
import { usePlayAll } from '../lib/reveal.js';
import { useTitle } from '../lib/useTitle.js';

export default function Methodology() {
  useTitle('SleepGap', 'The data we used, the comparisons we ran, and what the data can\u2019t tell us.');
  const ref = usePlayAll();
  return (
    <>
      <main ref={ref}>
        <section className="band band-paper" aria-labelledby="page-title">
          <img src="/img/3.webp" alt="" className="section-moon" style={{ right: 40, top: 50, width: 180, height: 140 }} />
          <div className="col-paper page-head" data-play="load">
            <h1 className="section-heading" id="page-title">
              <Mask>How we</Mask>{' '}
              <Mask>did it</Mask>
            </h1>
            <p className="page-intro fade-up">Four datasets, a few careful comparisons, and some honest limits.</p>
            <nav className="jump-nav fade-up" aria-label="Sections on this page">
              <a href="#data">The data</a><a href="#pipeline">From files to site</a><a href="#steps">The steps</a><a href="#limits">What it can’t tell us</a>
            </nav>
          </div>
        </section>

        <section className="band band-dark f-section" id="data" data-play="scroll">
          <img src="/img/2.webp" alt="" className="section-moon" />
          <div className="col-dark">
            <h2 className="section-heading"><Mask>The data</Mask></h2>
            <div className="table-grid" role="table" aria-label="Data sources">
              <div className="table-row" role="row">
                <div className="table-cell" role="columnheader"><span className="table-header-word">What</span></div>
                <div className="table-cell" role="columnheader"><span className="table-header-word">Source</span></div>
                <div className="table-cell" role="columnheader"><span className="table-header-word">Years</span></div>
              </div>
              <div className="table-row" role="row">
                <div className="table-cell" role="cell">Sleep</div>
                <div className="table-cell" role="cell">CDC’s <a href="https://www.cdc.gov/brfss/annual_data/annual_data.htm" target="_blank" rel="noopener noreferrer">Behavioral Risk Factor Surveillance System</a> (<Link to="/glossary#brfss">BRFSS</Link>), a yearly phone survey of U.S. adults</div>
                <div className="table-cell" role="cell">2013, 2014, 2016, 2018, 2020, 2022</div>
              </div>
              <div className="table-row" role="row">
                <div className="table-cell" role="cell">State bills</div>
                <div className="table-cell" role="cell"><a href="https://legiscan.com/datasets" target="_blank" rel="noopener noreferrer">LegiScan bill datasets</a> for 767 legislative sessions in all 50 states and DC</div>
                <div className="table-cell" role="cell">2011–2023</div>
              </div>
              <div className="table-row" role="row">
                <div className="table-cell" role="cell">Labor laws</div>
                <div className="table-cell" role="cell">Start dates coded by hand from <a href="https://www.kff.org/" target="_blank" rel="noopener noreferrer">KFF</a>, <a href="https://www.abetterbalance.org/" target="_blank" rel="noopener noreferrer">A Better Balance</a> and <a href="https://www.ncsl.org/" target="_blank" rel="noopener noreferrer">NCSL</a>; minimum wages from <a href="https://github.com/benzipperer/historicalminwage" target="_blank" rel="noopener noreferrer">Vaghul &amp; Zipperer</a></div>
                <div className="table-cell" role="cell">2013–2022</div>
              </div>
              <div className="table-row" role="row">
                <div className="table-cell" role="cell">Politics</div>
                <div className="table-cell" role="cell"><a href="https://doi.org/10.7910/DVN/42MVDX" target="_blank" rel="noopener noreferrer">MIT Election Data and Science Lab</a> presidential returns</div>
                <div className="table-cell" role="cell">2020, 2024</div>
              </div>
            </div>
            <div className="display-lines">
              <p className="display-line fade-up">2.64 million adults</p>
              <p className="display-line fade-up">1.27 million bills</p>
              <p className="display-line fade-up">50 states + DC</p>
            </div>
            <h3 className="sub-heading is-spaced fade-up" id="pipeline">From raw files to this site</h3>
            <ul className="plain-list">
              <li className="fade-up"><Hl>Downloaded.</Hl> CDC survey files one year at a time, keeping only the questions we use, plus the bill, law and election tables. About 460 MB in all.</li>
              <li className="fade-up"><Hl>Cleaned.</Hl> We turned codes into labels (state numbers into names, job and income codes into groups), dropped impossible sleep answers (under 1 or over 24 hours), and joined six survey years into one file.</li>
              <li className="fade-up"><Hl>Summed up.</Hl> We worked out weighted rates for every state, year and group, then hid any group with fewer than 50 people so no one can be singled out.</li>
              <li className="fade-up"><Hl>Published.</Hl> This site and its chat use only those summaries (about 9 MB) and public bill titles. Nobody’s individual survey answers are online.</li>
              <li className="fade-up"><Hl>Shared.</Hl> Every script is <a href="https://github.com/anthony-lamelas/sleepgap" target="_blank" rel="noopener noreferrer">on GitHub</a>, so anyone can rerun the whole thing.</li>
            </ul>
          </div>
        </section>

        <section className="band band-paper f-section" id="steps" data-play="scroll">
          <img src="/img/4.webp" alt="" className="section-moon" />
          <div className="col-paper">
            <h2 className="section-heading"><Mask>The steps</Mask></h2>
            <ol className="steps">
              <li className="fade-up"><div><p className="step-title">Count short sleep</p><p className="step-body">The survey asks, “On average, how many hours of sleep do you get in a 24-hour period?” Under 7 hours counts as <Link to="/glossary#short-sleep">short sleep</Link>, the <a href="https://doi.org/10.15585/mmwr.mm6506a1" target="_blank" rel="noopener noreferrer">CDC’s cutoff</a>. 5 hours or less counts as very short.</p></div></li>
              <li className="fade-up"><div><p className="step-title">Weight every answer</p><p className="step-body">Each person has a <Link to="/glossary#survey-weight">survey weight</Link>, so the totals match each state’s real adult population.</p></div></li>
              <li className="fade-up"><div><p className="step-title">Compare like with like</p><p className="step-body">States differ in who lives there. We <Link to="/glossary#adjusted-rate">adjusted</Link> each state’s rate for age, sex, race, education, income and job type, so we compare similar people.</p></div></li>
              <li className="fade-up"><div><p className="step-title">Score each state’s protections</p><p className="step-body">One point each for paid sick leave, paid family leave, a minimum wage at least $1 above the federal $7.25, and no right-to-work law (0–4). A law counts if it was in effect by July 1 of the survey year.</p></div></li>
              <li className="fade-up"><div><p className="step-title">Compare each state with itself</p><p className="step-body">With <Link to="/glossary#fixed-effects">two-way fixed effects</Link> we ask: when a state added a protection, did its workers’ short sleep change compared with other states that same year?</p></div></li>
              <li className="fade-up"><div><p className="step-title">Shuffle to test for luck</p><p className="step-body">We randomly swapped states’ law histories 500 times. If the real link is bigger than almost all the shuffled ones, it’s unlikely to be luck (<Link to="/glossary#permutation-test">permutation test</Link>).</p></div></li>
              <li className="fade-up"><div><p className="step-title">Run a check group</p><p className="step-body">Retirees mostly don’t work, so labor laws shouldn’t change their sleep. A big link for retirees would hint at something other than work (<Link to="/glossary#placebo-test">placebo test</Link>).</p></div></li>
              <li className="fade-up"><div><p className="step-title">Find the sleep bills</p><p className="step-body">Keyword rules scanned 1.27 million bill titles and summaries and found 1,104 bills about sleep in six types. We hand-checked the 133 that passed, leaving 101 unique laws.</p></div></li>
              <li className="fade-up"><div><p className="step-title">Sort every law by topic</p><p className="step-body">18 states tag their bills by subject. We trained a <Link to="/glossary#classifier">text classifier</Link> on 27,512 tagged bills and used it to label all 261,372 enacted bills. On states it had never seen, it was right 65% of the time.</p></div></li>
              <li className="fade-up"><div><p className="step-title">Add politics</p><p className="step-body">States are Blue (under 45% Republican in 2020), Purple (45–55%) or Red (over 55%). The state-by-state chart in Findings uses the 2024 vote instead; the result is the same.</p></div></li>
            </ol>
          </div>
        </section>

        <section className="band band-dark f-section" id="limits" data-play="scroll">
          <img src="/img/1.webp" alt="" className="section-moon" />
          <div className="col-dark">
            <h2 className="section-heading">
              <Mask>What it can’t</Mask>{' '}
              <Mask>tell us</Mask>
            </h2>
            <ul className="plain-list">
              <li className="fade-up"><Hl>Cause and effect.</Hl> We see laws and sleep move together, not that one causes the other.</li>
              <li className="fade-up">Sleep is self-reported, as one number per person. We know nothing about sleep quality or timing.</li>
              <li className="fade-up">The CDC skipped the sleep question in 2015, 2017, 2019 and 2021, and 2020 was a pandemic year.</li>
              <li className="fade-up">We know a person’s state, not their own job benefits. Some people in “no protection” states have paid leave at work.</li>
              <li className="fade-up">Law start dates were coded by hand, and city-level laws (like local minimum wages) aren’t included.</li>
              <li className="fade-up">Bill topics come from a model that gets about one in three wrong.</li>
            </ul>
          </div>
        </section>

      </main>
      <Footer next="/glossary" nextLabel="Glossary" />
    </>
  );
}
