# ReviewBudget
### Who gets the human review?

An interactive decision lab for comparing limited-capacity review strategies. It shows how a selection rule affects precision, recall and group selection rates.

**Every case is generated in the browser.** There are no real people, external data, APIs or network requests. The labels and group membership are synthetic. The project demonstrates allocation tradeoffs and does not evaluate real-world fairness.

## Run it
Open `index.html` in any modern browser. No installation or server required.

## Try it
1. Set review capacity to 160 of 900 cases.
2. Compare highest predicted risk with highest uncertainty.
3. Select risk with group balancing, then change the scenario seed.
4. Watch precision, recall and group selection shares update.
5. Export the synthetic queue as CSV.

## What it measures
- Precision among selected cases.
- Recall among all cases meeting the synthetic review rule.
- Selected share within each synthetic group.
- The spread between group selection rates.
- Risk and uncertainty for each case.

The balanced strategy adds a small group-specific adjustment to the ranking score. It is an illustrative intervention, not a fairness guarantee. Equal selection rates can conceal different error rates, base rates or label quality.

## Implementation
Single-page HTML, CSS, Canvas and vanilla JavaScript. A seeded pseudorandom generator produces reproducible scenarios. The exported CSV includes scores, labels and selections.

## Current limits and next experiments
Synthetic distributions cannot establish performance on a real workflow. Next steps include testing score calibration, asymmetric review costs, subgroup precision and recall, deterministic seed-based regression fixtures, and comparisons with random selection. Any real dataset would need documented permission and careful privacy review before use.

## Portfolio note
This is an independently authored prototype. Report its synthetic evaluation as a simulation. Do not describe it as deployed, validated on users, or proven fair.
