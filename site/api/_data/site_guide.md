# SleepGap site guide (what each page says and shows; generated from the built site)


=== PAGE: Home (sleepgap.vercel.app/) ===
# Does state policy affect sleep?
We matched a decade of CDC sleep surveys with each state’s labor laws and 1.27 million state bills.
From 2013–14 to 2022, short sleep among wage workers rose 3.2 points in states with no labor protections, and 1.5 points in states with the most.

=== PAGE: Findings (sleepgap.vercel.app/findings) ===
# What does the data say?
Eight things we found, from workers’ sleep to what statehouses pass.
[SECTION] 01 · the gap
# Workers slept less everywhere, but the drop was twice as big where labor protections are thin.
[CHART] "Share of wage workers sleeping under 7 hours" (adjusted for age, sex, race, education and income · states grouped by protections in 2022) | axis titles: COVID / Survey year / Wage workers sleeping < 7 h (%) | labels: 1 protection, 2 protections, None, 3–4 protections
The four protections: paid sick leave, paid family leave, a minimum wage at least $1 above the federal $7.25, and no right-to-work law.
Change compares the average of 2013 and 2014 with 2022. The CDC didn’t ask about sleep in 2015, 2017, 2019 or 2021, so the lines skip those years.
[SECTION] 02 · one law at a time
# Within a state, each added protection went with about 0.8 points less short sleep for workers.
[CHART] "Change in short sleep for each added protection" (same state, over time · dots = estimate, lines = 95% range) | axis titles: Change in short sleep per added protection (percentage points) / Group of adults / ← less short sleep | labels: Wage employees, Low-income wage employees, All adults, Retirees (check group)
Retirees are our check group. They mostly don’t work, so labor laws shouldn’t touch their sleep, and their change is smaller and could be chance. That points to work as the link.
Paid sick leave on its own showed the largest link: −1.5 points for wage workers.
[SECTION] 03 · who
# The link is strongest for workers with the least cushion.
[CHART] "Change in short sleep for each added protection, by type of worker" (wage workers only · dots = estimate, lines = 95% range · white = average of all wage workers (−0.89)) | axis titles: Change in short sleep per added protection (percentage points) / Wage workers who are… / ← less short sleep | labels: All wage workers, Uninsured, Hispanic, Men, Income under $35k, No college degree, Renters, White, Women, College grads, Black
On average, each added protection goes with 0.89 points less short sleep among wage workers (the white dot). Uninsured (−2.3) and Hispanic (−1.6) workers sit well left of that; most other groups are close to it. Black workers (orange) are the exception: their range crosses 0, so we can’t tell their link apart from none.
[SECTION] 04 · the exception
# For Black workers, no gap opened up.
[CHART] "How much short sleep rose among wage workers" (change from 2013–14 to 2018–22, by state group) | axis titles: Wage workers, by race / Rise in short sleep (percentage points) | legend: No protections, 3–4 protections | labels: All wage workers, White, Hispanic, Black
Black workers’ short sleep rose about the same in both kinds of states. Research on sleep equity ties Black Americans’ shorter sleep to stress and discrimination, which these four laws don’t address.
[SECTION] 05 · grain of salt
# This is a link, not proof.
- 01In some states, short sleep was already falling one or two surveys before their laws started.
- 02If each state gets its own long-run trend, the link disappears.
- 032020 was odd: short sleep dipped, most in high-protection states, maybe from remote work. The gap was already there in 2018, though.
- 04States that pass labor laws differ in many other ways. We can’t rule all of them out.
[SECTION] 06 · red and blue
# Worker sleep got worse fastest in redder states.
[CHART] "Each dot is a state" (dashed line = overall trend · correlation r = +0.52) | axis titles: Republican share of the 2024 presidential vote (%) / Change in worker short sleep, 2013–14 to 2018–22 (pts) | legend: Blue, Purple, Red | labels: MA, MN, WA, SC, CT, NV, RI, MI, MD, GA, NY, VT, OK, OR, AL, AK, MT, DE, DC, IL, NM, UT, FL, NE, OH, KY, IN, NJ, AZ, CA
How a state votes barely predicts how much its people sleep overall. It does predict which way worker sleep moved: South Dakota (+6.9), Tennessee (+6.4) and Kansas (+5.4) got worse, while Massachusetts (−1.6) improved.
Republican share of the two-party vote in 2024 (MIT Election Lab). Blue = under 45%, Purple = 45–55%, Red = over 55%. Using 2020 instead gives the same link (r = +0.52). Elsewhere on this site, Blue, Purple and Red use the 2020 vote.
[SECTION] 07 · statehouses
# Blue states treat sleep as a work issue. Red states treat it as a clock issue.
[CHART] "Sleep bills, per 10,000 bills introduced" (1,104 state bills about sleep, 2011–2023) | axis titles: Type of sleep bill / Bills per 10,000 introduced | legend: Blue states, Purple states, Red states | labels: Work hours, Daylight saving, Infant safe sleep, Sleep health, School start times, Sleeping in public
[CHART] "Work-hour laws actually passed" (101 hand-checked sleep laws) | axis titles: What the law does / Laws enacted, 2011–2023 | legend: Blue, Purple, Red | labels: Protect workers, Loosen limits
[CHART] "Daylight saving bills each year" (all states) | axis titles: Year / Bills introduced
Most daylight saving laws say “permanent daylight time, if Congress allows.” Sleep doctors (the AASM) recommend permanent standard time instead.
[SECTION] a few real examples
- CO HB1401 · 2022protectsHospital Nurse Staffing Standards
- NY S06578 · 2019protectsEnacts the farm laborers fair labor practices act: grants collective bargaining rights to farm laborers; requires emp…
- OR SB1513 · 2022protectsRelating to mandatory overtime shifts.
- WI SB669 · 2019loosensAn exception to federal hours of service requirements and modifying an administrative rule related to the exception. …
- AL HB298 · 2015loosensCommercial motor vehicles in intrastate transportation, allowable variances for hours of service limitations accordin…
[SECTION] 08 · everything else
# Of 261,372 enacted bills, red states pass more tax and budget laws; blue states more on labor, housing and families.
[CHART] "Share of each state’s enacted bills, by topic" (average state, 2011–2023 · topics sorted by a machine-learning model) | axis titles: Bill topic / Share of enacted bills (%) | legend: Blue states, Purple states, Red states | labels: Taxes & budget, Health, Families & social services, Housing & property, Labor & employment
No topic’s share predicted a state’s sleep changes. The mix of laws differs by party; on its own it doesn’t explain sleep.

=== PAGE: Methodology (sleepgap.vercel.app/methodology) ===
# How we did it
Four datasets, a few careful comparisons, and some honest limits.
## The data
[ROW] What | Source | Years
[ROW] Sleep | CDC’s Behavioral Risk Factor Surveillance System (BRFSS), a yearly phone survey of U.S. adults | 2013, 2014, 2016, 2018, 2020, 2022
[ROW] State bills | LegiScan bill datasets for 767 legislative sessions in all 50 states and DC | 2011–2023
[ROW] Labor laws | Start dates coded by hand from KFF, A Better Balance and NCSL; minimum wages from Vaghul & Zipperer | 2013–2022
[ROW] Politics | MIT Election Data and Science Lab presidential returns | 2020, 2024
# 2.64 million adults
# 1.27 million bills
# 50 states + DC
## From raw files to this site
- Downloaded. CDC survey files one year at a time, keeping only the questions we use, plus the bill, law and election tables. About 460 MB in all.
- Cleaned. We turned codes into labels (state numbers into names, job and income codes into groups), dropped impossible sleep answers (under 1 or over 24 hours), and joined six survey years into one file.
- Summed up. We worked out weighted rates for every state, year and group, then hid any group with fewer than 50 people so no one can be singled out.
- Published. This site and its chat use only those summaries (about 9 MB) and public bill titles. Nobody’s individual survey answers are online.
- Shared. Every script is on GitHub, so anyone can rerun the whole thing.
## The steps
Count short sleep
The survey asks, “On average, how many hours of sleep do you get in a 24-hour period?” Under 7 hours counts as short sleep, the CDC’s cutoff. 5 hours or less counts as very short.
Weight every answer
Each person has a survey weight, so the totals match each state’s real adult population.
Compare like with like
States differ in who lives there. We adjusted each state’s rate for age, sex, race, education, income and job type, so we compare similar people.
Score each state’s protections
One point each for paid sick leave, paid family leave, a minimum wage at least $1 above the federal $7.25, and no right-to-work law (0–4). A law counts if it was in effect by July 1 of the survey year.
Compare each state with itself
With two-way fixed effects we ask: when a state added a protection, did its workers’ short sleep change compared with other states that same year?
Shuffle to test for luck
We randomly swapped states’ law histories 500 times. If the real link is bigger than almost all the shuffled ones, it’s unlikely to be luck (permutation test).
Run a check group
Retirees mostly don’t work, so labor laws shouldn’t change their sleep. A big link for retirees would hint at something other than work (placebo test).
Find the sleep bills
Keyword rules scanned 1.27 million bill titles and summaries and found 1,104 bills about sleep in six types. We hand-checked the 133 that passed, leaving 101 unique laws.
Sort every law by topic
18 states tag their bills by subject. We trained a text classifier on 27,512 tagged bills and used it to label all 261,372 enacted bills. On states it had never seen, it was right 65% of the time.
Add politics
States are Blue (under 45% Republican in 2020), Purple (45–55%) or Red (over 55%). The state-by-state chart in Findings uses the 2024 vote instead; the result is the same.
## What it can’t tell us
- Cause and effect. We see laws and sleep move together, not that one causes the other.
- Sleep is self-reported, as one number per person. We know nothing about sleep quality or timing.
- The CDC skipped the sleep question in 2015, 2017, 2019 and 2021, and 2020 was a pandemic year.
- We know a person’s state, not their own job benefits. Some people in “no protection” states have paid leave at work.
- Law start dates were coded by hand, and city-level laws (like local minimum wages) aren’t included.
- Bill topics come from a model that gets about one in three wrong.

=== PAGE: Sources (sleepgap.vercel.app/sources) ===
# Sources
The data and research behind every number on this site.
## Data
- Centers for Disease Control and Prevention. (2013–2022). Behavioral Risk Factor Surveillance System survey data [Data set]. U.S. Department of Health and Human Services. cdc.gov/brfsssleep hours and demographics, 2.64 million adults
- LegiScan. (2024). State legislative datasets, 2011–2023 [Data set]. legiscan.com/datasets1.27 million bills, 767 sessions; subject tags for 18 states
- Vaghul, K., & Zipperer, B. (2016). Historical state and sub-state minimum wage data (Version 1.4.0) [Data set]. Washington Center for Equitable Growth. github.com/benzipperer/historicalminwagestate minimum wages
- MIT Election Data and Science Lab. (2017). U.S. President 1976–2024 (Version 2025-11-20) [Data set]. Harvard Dataverse. doi.org/10.7910/DVN/42MVDX2020 and 2024 Republican vote share
- KFF. (n.d.). Status of state Medicaid expansion decisions. kff.orgMedicaid expansion dates
- A Better Balance. (n.d.). Overview of paid sick time laws in the United States and Comparative chart of paid family and medical leave laws in the United States. abetterbalance.orgpaid sick and family leave start dates
- National Conference of State Legislatures. (n.d.). Right-to-work states. ncsl.orgright-to-work laws
- Grossmann, M., Jordan, M. P., & McCrain, J. (2021). The Correlates of State Policy and the structure of state panel data. State Politics & Policy Quarterly, 21(4), 430–450. doi.org/10.1017/spq.2021.17background state policy data
## Research
- Watson, N. F., Badr, M. S., Belenky, G., Bliwise, D. L., Buxton, O. M., Buysse, D., … Tasali, E. (2015). Recommended amount of sleep for a healthy adult: A joint consensus statement of the American Academy of Sleep Medicine and Sleep Research Society. Sleep, 38(6), 843–844. doi.org/10.5665/sleep.4716the 7-hour cutoff
- Liu, Y., Wheaton, A. G., Chapman, D. P., Cunningham, T. J., Lu, H., & Croft, J. B. (2016). Prevalence of healthy sleep duration among adults — United States, 2014. Morbidity and Mortality Weekly Report, 65(6), 137–141. doi.org/10.15585/mmwr.mm6506a1how the CDC measures short sleep with BRFSS
- Slopen, N., Lewis, T. T., & Williams, D. R. (2016). Discrimination and sleep: A systematic review. Sleep Medicine, 18, 88–95. doi.org/10.1016/j.sleep.2015.01.012stress, discrimination and Black Americans’ sleep
- Jackson, C. L., Redline, S., & Emmons, K. M. (2015). Sleep as a potential fundamental contributor to disparities in cardiovascular health. Annual Review of Public Health, 36, 417–440. doi.org/10.1146/annurev-publhealth-031914-122838racial gaps in sleep
- Rishi, M. A., Ahmed, O., Barrantes Perez, J. H., Berneking, M., Dombrowsky, J., Flynn-Evans, E. E., … Gurubhagavatula, I. (2020). Daylight saving time: An American Academy of Sleep Medicine position statement. Journal of Clinical Sleep Medicine, 16(10), 1781–1784. doi.org/10.5664/jcsm.8780permanent standard time
- Adolescent Sleep Working Group, Committee on Adolescence, & Council on School Health. (2014). School start times for adolescents. Pediatrics, 134(3), 642–649. doi.org/10.1542/peds.2014-16978:30 a.m. school start recommendation
- Moon, R. Y., Carlin, R. F., Hand, I., & Task Force on Sudden Infant Death Syndrome. (2022). Sleep-related infant deaths: Updated 2022 recommendations for reducing infant deaths in the sleep environment. Pediatrics, 150(1), e2022057990. doi.org/10.1542/peds.2022-057990infant safe sleep
