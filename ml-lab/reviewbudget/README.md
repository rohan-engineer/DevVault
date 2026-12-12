# ReviewBudget
### Who gets the human review?

An interactive decision lab for comparing limited-capacity review strategies. It shows how a selection rule affects precision, recall and group selection rates.

**Every case is generated in the browser.** There are no real people, external data, APIs or network requests. The labels and group membership are synthetic. The project demonstrates allocation tradeoffs and does not evaluate real-world fairness.

[Open the interactive demo](https://reviewbudget-rohan.gauzyshell1.chatgpt.site)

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

## Reproduce the comparison

At seed 17, 154 of 900 synthetic cases have a hidden score above 0.58. For 160 slots, risk ranking finds 89, uncertainty ranking finds 31, and group-adjusted risk finds 87. The last rule adds 0.04 for A, subtracts 0.01 for B and subtracts 0.03 for C. Ties preserve case order. Uncertainty scales simulated score noise. No model is fitted.

The CSV retains full score precision so rankings can be reconstructed. With Playwright and Chrome installed, run `node browser-check.cjs` to verify all three strategies, two extreme settings and the default, CSV contents, scenario wraparound and page widths. An optional URL tests a hosted copy.

## Limitations

These comparisons describe a simulated queue. Selection rates alone cannot establish fairness. Future work could compare subgroup error rates and the costs of missed cases. Built with AI assistance.
