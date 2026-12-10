import Footer from '../components/Footer.jsx';
import { Mask } from '../components/Reveal.jsx';
import { usePlayAll } from '../lib/reveal.js';
import { useTitle } from '../lib/useTitle.js';

export default function Sources() {
  useTitle('SleepGap', 'Data sets and research behind this site.');
  const ref = usePlayAll();
  return (
    <>
      <main ref={ref}>
        <section className="band band-paper" style={{ paddingBottom: 110 }} aria-labelledby="page-title">
          <img src="/img/2.webp" alt="" className="section-moon" style={{ right: 100, top: 60, width: 130, height: 100 }} />
          <div className="col-paper page-head" style={{ paddingBottom: '0' }} data-play="load">
            <h1 className="section-heading" id="page-title"><Mask>Sources</Mask></h1>
            <p className="page-intro fade-up">The data and research behind every number on this site.</p>
          </div>

          <div className="col-paper" data-play="scroll">
            <div className="sources-group fade-up">
              <h2 className="sub-heading">Data</h2>
              <ul className="sources-list">
                <li className="source-row">Centers for Disease Control and Prevention. (2013–2022). <em>Behavioral Risk Factor Surveillance System survey data</em> [Data set]. U.S. Department of Health and Human Services. <a href="https://www.cdc.gov/brfss/annual_data/annual_data.htm" target="_blank" rel="noopener noreferrer">cdc.gov/brfss</a><span className="source-use">sleep hours and demographics, 2.64 million adults</span></li>
                <li className="source-row">LegiScan. (2024). <em>State legislative datasets, 2011–2023</em> [Data set]. <a href="https://legiscan.com/datasets" target="_blank" rel="noopener noreferrer">legiscan.com/datasets</a><span className="source-use">1.27 million bills, 767 sessions; subject tags for 18 states</span></li>
                <li className="source-row">Vaghul, K., &amp; Zipperer, B. (2016). <em>Historical state and sub-state minimum wage data</em> (Version 1.4.0) [Data set]. Washington Center for Equitable Growth. <a href="https://github.com/benzipperer/historicalminwage" target="_blank" rel="noopener noreferrer">github.com/benzipperer/historicalminwage</a><span className="source-use">state minimum wages</span></li>
                <li className="source-row">MIT Election Data and Science Lab. (2017). <em>U.S. President 1976–2024</em> (Version 2025-11-20) [Data set]. Harvard Dataverse. <a href="https://doi.org/10.7910/DVN/42MVDX" target="_blank" rel="noopener noreferrer">doi.org/10.7910/DVN/42MVDX</a><span className="source-use">2020 and 2024 Republican vote share</span></li>
                <li className="source-row">KFF. (n.d.). <em>Status of state Medicaid expansion decisions</em>. <a href="https://www.kff.org/" target="_blank" rel="noopener noreferrer">kff.org</a><span className="source-use">Medicaid expansion dates</span></li>
                <li className="source-row">A Better Balance. (n.d.). <em>Overview of paid sick time laws in the United States</em> and <em>Comparative chart of paid family and medical leave laws in the United States</em>. <a href="https://www.abetterbalance.org/" target="_blank" rel="noopener noreferrer">abetterbalance.org</a><span className="source-use">paid sick and family leave start dates</span></li>
                <li className="source-row">National Conference of State Legislatures. (n.d.). <em>Right-to-work states</em>. <a href="https://www.ncsl.org/" target="_blank" rel="noopener noreferrer">ncsl.org</a><span className="source-use">right-to-work laws</span></li>
                <li className="source-row">Grossmann, M., Jordan, M. P., &amp; McCrain, J. (2021). The Correlates of State Policy and the structure of state panel data. <em>State Politics &amp; Policy Quarterly, 21</em>(4), 430–450. <a href="https://doi.org/10.1017/spq.2021.17" target="_blank" rel="noopener noreferrer">doi.org/10.1017/spq.2021.17</a><span className="source-use">background state policy data</span></li>
              </ul>
            </div>

            <div className="sources-group fade-up">
              <h2 className="sub-heading">Research</h2>
              <ul className="sources-list">
                <li className="source-row">Watson, N. F., Badr, M. S., Belenky, G., Bliwise, D. L., Buxton, O. M., Buysse, D., … Tasali, E. (2015). Recommended amount of sleep for a healthy adult: A joint consensus statement of the American Academy of Sleep Medicine and Sleep Research Society. <em>Sleep, 38</em>(6), 843–844. <a href="https://doi.org/10.5665/sleep.4716" target="_blank" rel="noopener noreferrer">doi.org/10.5665/sleep.4716</a><span className="source-use">the 7-hour cutoff</span></li>
                <li className="source-row">Liu, Y., Wheaton, A. G., Chapman, D. P., Cunningham, T. J., Lu, H., &amp; Croft, J. B. (2016). Prevalence of healthy sleep duration among adults — United States, 2014. <em>Morbidity and Mortality Weekly Report, 65</em>(6), 137–141. <a href="https://doi.org/10.15585/mmwr.mm6506a1" target="_blank" rel="noopener noreferrer">doi.org/10.15585/mmwr.mm6506a1</a><span className="source-use">how the CDC measures short sleep with BRFSS</span></li>
                <li className="source-row">Slopen, N., Lewis, T. T., &amp; Williams, D. R. (2016). Discrimination and sleep: A systematic review. <em>Sleep Medicine, 18</em>, 88–95. <a href="https://doi.org/10.1016/j.sleep.2015.01.012" target="_blank" rel="noopener noreferrer">doi.org/10.1016/j.sleep.2015.01.012</a><span className="source-use">stress, discrimination and Black Americans’ sleep</span></li>
                <li className="source-row">Jackson, C. L., Redline, S., &amp; Emmons, K. M. (2015). Sleep as a potential fundamental contributor to disparities in cardiovascular health. <em>Annual Review of Public Health, 36</em>, 417–440. <a href="https://doi.org/10.1146/annurev-publhealth-031914-122838" target="_blank" rel="noopener noreferrer">doi.org/10.1146/annurev-publhealth-031914-122838</a><span className="source-use">racial gaps in sleep</span></li>
                <li className="source-row">Rishi, M. A., Ahmed, O., Barrantes Perez, J. H., Berneking, M., Dombrowsky, J., Flynn-Evans, E. E., … Gurubhagavatula, I. (2020). Daylight saving time: An American Academy of Sleep Medicine position statement. <em>Journal of Clinical Sleep Medicine, 16</em>(10), 1781–1784. <a href="https://doi.org/10.5664/jcsm.8780" target="_blank" rel="noopener noreferrer">doi.org/10.5664/jcsm.8780</a><span className="source-use">permanent standard time</span></li>
                <li className="source-row">Adolescent Sleep Working Group, Committee on Adolescence, &amp; Council on School Health. (2014). School start times for adolescents. <em>Pediatrics, 134</em>(3), 642–649. <a href="https://doi.org/10.1542/peds.2014-1697" target="_blank" rel="noopener noreferrer">doi.org/10.1542/peds.2014-1697</a><span className="source-use">8:30 a.m. school start recommendation</span></li>
                <li className="source-row">Moon, R. Y., Carlin, R. F., Hand, I., &amp; Task Force on Sudden Infant Death Syndrome. (2022). Sleep-related infant deaths: Updated 2022 recommendations for reducing infant deaths in the sleep environment. <em>Pediatrics, 150</em>(1), e2022057990. <a href="https://doi.org/10.1542/peds.2022-057990" target="_blank" rel="noopener noreferrer">doi.org/10.1542/peds.2022-057990</a><span className="source-use">infant safe sleep</span></li>
              </ul>
            </div>
          </div>
        </section>

      </main>
      <Footer next="/chat" nextLabel="Ask the data" />
    </>
  );
}
