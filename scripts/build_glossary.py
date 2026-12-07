"""Single source for glossary terms -> site/glossary.html and site/api/_data/glossary.json."""
import html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"

TERMS = [
    ("aasm", "AASM", "The American Academy of Sleep Medicine, the main professional group for U.S. sleep doctors."),
    ("adjusted-rate", "Adjusted rate", "A rate recalculated as if every state had the same mix of people (age, sex, race, education, income, job type), so differences aren’t just about who lives there."),
    ("association", "Association", "When two things move together. It doesn’t say which causes which, or whether something else causes both.", "causation"),
    ("brfss", "BRFSS", "The Behavioral Risk Factor Surveillance System: the CDC’s yearly phone survey of more than 400,000 U.S. adults about health habits, including sleep."),
    ("causation", "Causation", "When one thing actually makes another happen. Showing it usually takes an experiment or a very strong natural comparison.", "association"),
    ("cdc", "CDC", "The Centers for Disease Control and Prevention, the U.S. public health agency that runs the BRFSS.", "brfss"),
    ("census-division", "Census division", "One of nine regional groups of states set by the U.S. Census Bureau, like New England or the Mountain states. We used them to compare states with their neighbors."),
    ("circadian-rhythm", "Circadian rhythm", "The body’s roughly 24-hour internal clock, set mainly by light, that controls when we feel sleepy and alert."),
    ("confidence-interval", "95% range (confidence interval)", "The range of values that fit the data well. If it crosses zero, the result could be chance."),
    ("correlation", "Correlation (r)", "A number from −1 to +1 for how closely two things line up. 0 means no straight-line link; +0.5 is a moderate positive link."),
    ("daylight-saving-time", "Daylight saving time (DST)", "Moving clocks an hour ahead in spring and back in fall. “Permanent DST” would keep the later summer clock all year.", "standard-time"),
    ("divergence", "Divergence", "When groups that started out similar move apart over time."),
    ("enacted-bill", "Enacted bill", "A bill that passed the legislature and became law."),
    ("hours-of-service", "Hours-of-service rules", "Limits on how long drivers, like truckers, can work before they must rest. Some state laws grant exceptions."),
    ("infant-safe-sleep", "Infant safe sleep", "Practices that lower the risk of sudden infant death, like putting babies to sleep on their backs in a bare crib."),
    ("labor-protection-index", "Labor-protection index", "Our 0–4 score for each state and year: one point each for paid sick leave, paid family leave, a minimum wage at least $1 above federal, and no right-to-work law."),
    ("legiscan", "LegiScan", "A service that collects bills from every U.S. state legislature. We used its bulk datasets."),
    ("low-income", "Low income", "In our charts, a household income under $35,000 a year."),
    ("mandatory-overtime", "Mandatory overtime ban", "A law that stops employers, often hospitals, from requiring nurses to work past their scheduled shift."),
    ("medicaid-expansion", "Medicaid expansion", "Extending Medicaid health coverage to most low-income adults under the Affordable Care Act. We tracked it but left it out of our index."),
    ("minimum-wage", "Minimum wage", "The lowest hourly pay allowed by law. The federal minimum has been $7.25 since 2009; many states set a higher one."),
    ("paid-family-leave", "Paid family leave", "Paid time off, usually through a state insurance program, to care for a new child or a seriously ill family member."),
    ("paid-sick-leave", "Paid sick leave", "A legal right to earn paid days off when you or a family member is sick."),
    ("partisan-lean", "Partisan lean (Blue, Purple, Red)", "Our grouping of states by the Republican share of the 2020 presidential vote: Blue under 45%, Purple 45–55%, Red over 55%."),
    ("percentage-point", "Percentage point", "The plain difference between two percentages. Going from 33% to 36% is a rise of 3 percentage points."),
    ("permutation-test", "Permutation test", "A check for luck: shuffle which state had which law history many times and see how often the shuffled data shows a link as big as the real one.", "p-value"),
    ("placebo-test", "Placebo test (check group)", "Running the same analysis on a group the policy shouldn’t affect, like retirees for labor laws. A big effect there would be a warning sign."),
    ("pre-trend", "Pre-trend", "A change that was already happening before a policy started. It makes it harder to credit the policy."),
    ("p-value", "p-value", "The chance of seeing a result at least this big if there were really no link. Under 0.05 usually means luck is an unlikely explanation.", "statistically-significant"),
    ("regression", "Regression", "A statistical method that estimates how one thing changes with another while holding other factors steady."),
    ("retiree", "Retiree", "A survey respondent who says they are retired. Our check group for labor laws."),
    ("right-to-work", "Right-to-work law", "A state law saying workers can’t be required to pay union fees to keep a job. It tends to weaken unions."),
    ("school-start-times", "School start times", "When the school day begins. Pediatricians recommend middle and high schools start at 8:30 a.m. or later."),
    ("self-reported", "Self-reported", "Information people give about themselves. People often over- or under-estimate their own sleep."),
    ("short-sleep", "Short sleep", "Sleeping less than 7 hours in 24 hours. Sleep experts recommend at least 7 hours a night for adults."),
    ("sleep-debt", "Sleep debt", "The running gap between the sleep you need and the sleep you get."),
    ("sleep-duration", "Sleep duration", "How many hours someone sleeps in a 24-hour period."),
    ("standard-time", "Standard time", "The “winter” clock. Sleep doctors favor keeping it all year because it better matches morning light to the body clock.", "daylight-saving-time"),
    ("statistically-significant", "Statistically significant", "Unlikely to be due to chance alone, usually p < 0.05. It doesn’t mean big or important."),
    ("survey-weight", "Survey weight", "A number attached to each answer so the sample matches the real population, for example counting under-surveyed groups more."),
    ("classifier", "Text classifier", "A computer model that learns to sort text into categories from labeled examples. Ours sorted bill titles into 17 topics."),
    ("fixed-effects", "Two-way fixed effects", "A method that compares each state only with itself over time and removes anything that hit every state in the same year, like a pandemic."),
    ("very-short-sleep", "Very short sleep", "Sleeping 5 hours or less in 24 hours."),
    ("wage-worker", "Wage worker", "Someone who works for pay for an employer, as opposed to self-employed, retired or not working. The survey calls this “employed for wages.”"),
]

def main():
    terms = sorted(TERMS, key=lambda t: t[1].lower())
    names = {t[0]: t[1] for t in TERMS}
    json.dump([{"id": t[0], "term": t[1], "definition": t[2]} for t in terms],
              open(SITE / "api" / "_data" / "glossary.json", "w"), ensure_ascii=False, indent=0)
    groups = {}
    for t in terms:
        groups.setdefault(t[1][0].upper() if t[1][0].isalpha() else "#", []).append(t)
    letters = "".join(f'<a href="#letter-{k}">{k}</a>' for k in groups)
    body = []
    for k, items in groups.items():
        rows = []
        for t in items:
            see = f' <span class="see">See also <a href="#{t[3]}">{html.escape(names[t[3]])}</a>.</span>' if len(t) > 3 else ""
            rows.append(f'          <div class="glossary-row" id="{t[0]}" data-text="{html.escape((t[1] + " " + t[2]).lower())}">\n'
                        f'            <div class="glossary-term"><span>{html.escape(t[1])}</span></div>\n'
                        f'            <div class="glossary-def">{html.escape(t[2])}{see}</div>\n          </div>')
        body.append(f'        <div class="letter-group fade-up" id="letter-{k}">\n          <h2 class="letter">{k}</h2>\n'
                    f'          <div class="glossary-table">\n' + "\n".join(rows) + '\n          </div>\n        </div>')
    page = TEMPLATE.replace("{{COUNT}}", str(len(terms))).replace("{{LETTERS}}", letters).replace("{{BODY}}", "\n".join(body))
    (SITE / "glossary.html").write_text(page, encoding="utf-8")
    print(len(terms), "terms")

TEMPLATE = open(Path(__file__).with_name("glossary_template.html"), encoding="utf-8").read()

if __name__ == "__main__":
    main()
