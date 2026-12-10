"""Single source for glossary terms -> site/api/_data/glossary.json (read by the Glossary page and the chat)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"

TERMS = [
    ("aasm", "AASM", "The American Academy of Sleep Medicine, the main professional group for U.S. sleep doctors."),
    ("adjusted-rate", "Adjusted rate", "A rate recalculated as if every state had the same mix of people (age, sex, race, education, income, job type), so differences aren’t just about who lives there."),
    ("association", "Association vs. causation", "An association means two things move together. Causation means one actually makes the other happen. This site shows associations: laws and sleep moving together, not proof that the laws changed anyone’s sleep. Showing cause usually takes an experiment or a very strong natural comparison."),
    ("brfss", "BRFSS", "The Behavioral Risk Factor Surveillance System: a yearly phone survey of more than 400,000 U.S. adults about health habits, including sleep. It is run by the CDC (Centers for Disease Control and Prevention), the U.S. public health agency."),
    ("confidence-interval", "95% range (confidence interval)", "The range of values that fit the data well. If it crosses zero, the result could be chance."),
    ("correlation", "Correlation (r)", "A number from −1 to +1 for how closely two things line up. 0 means no straight-line link; +0.5 is a moderate positive link."),
    ("daylight-saving-time", "Daylight saving time (DST)", "Moving clocks an hour ahead in spring and back in fall. “Permanent DST” would keep the later summer clock all year.", "standard-time"),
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
    ("permutation-test", "Permutation test", "A check for luck: shuffle which state had which law history many times and see how often the shuffled data shows a link as big as the real one."),
    ("placebo-test", "Placebo test (check group)", "Running the same analysis on a group the policy shouldn’t affect. Ours is retirees (survey answerers who say they are retired): they mostly don’t work, so labor laws shouldn’t change their sleep. A big link there would be a warning sign."),
    ("pre-trend", "Pre-trend", "A change that was already happening before a policy started. It makes it harder to credit the policy."),
    ("right-to-work", "Right-to-work law", "A state law saying workers can’t be required to pay union fees to keep a job. It tends to weaken unions."),
    ("school-start-times", "School start times", "When the school day begins. Pediatricians recommend middle and high schools start at 8:30 a.m. or later."),
    ("self-reported", "Self-reported", "Information people give about themselves. People often over- or under-estimate their own sleep."),
    ("short-sleep", "Short sleep", "Sleeping less than 7 hours in 24 hours, the CDC’s cutoff; experts recommend at least 7 hours a night for adults. Very short sleep is 5 hours or less. Both come from one survey question: how many hours you sleep in a typical 24 hours."),
    ("standard-time", "Standard time", "The “winter” clock. Sleep doctors favor keeping it all year because it better matches morning light to the body clock.", "daylight-saving-time"),
    ("survey-weight", "Survey weight", "A number attached to each answer so the sample matches the real population, for example counting under-surveyed groups more."),
    ("classifier", "Text classifier", "A computer model that learns to sort text into categories from labeled examples. Ours sorted bill titles into 17 topics."),
    ("fixed-effects", "Two-way fixed effects", "A method that compares each state only with itself over time and removes anything that hit every state in the same year, like a pandemic."),
    ("wage-worker", "Wage worker", "Someone who works for pay for an employer, as opposed to self-employed, retired or not working. The survey calls this “employed for wages.”"),
]

def main():
    terms = sorted(TERMS, key=lambda t: t[1].lower())
    names = {t[0]: t[1] for t in TERMS}
    json.dump([{"id": t[0], "term": t[1], "definition": t[2], **({"see": t[3]} if len(t) > 3 else {})} for t in terms],
              open(SITE / "api" / "_data" / "glossary.json", "w"), ensure_ascii=False, indent=0)
    print(len(terms), "terms")

if __name__ == "__main__":
    main()
