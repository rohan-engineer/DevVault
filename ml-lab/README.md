# ML Lab · What breaks when conditions change?

Three independent Python experiments. Each compares a baseline against a change in assumptions.

## [InkShift](inkshift.py) · One pixel changes everything

On 450 held-out scikit-learn digits, shifting images one pixel right dropped logistic regression accuracy from **96.22% to 40.89%**. Training with zero-padded horizontal translations restored shifted accuracy to **91.33%**, at a cost of 3.11 percentage points on centered digits. The split precedes augmentation. This measures a known perturbation on 8×8 images.

## [PulseWatch](pulsewatch.py) · When the baseline has a clock

A synthetic hourly traffic trace contains 40 days of training history and 20 days of evaluation with 20 injected spikes. At the 99th percentile of training residuals, hourly medians caught **18 of 20** spikes versus **5 of 20** for a global median. False alerts rose from 3 to 8. A team with limited review capacity should evaluate that cost before changing thresholds.

## [Dispatch](dispatch.py) · When yesterday's best choice stops working

Three simulated options swap response rates halfway through 3,000 decisions. Across 30 paired seeds, mean cumulative expected regret was **150.00** for rotation, **110.32** for Thompson sampling and **77.32** with discounted observations. Regret sums the gap between the best available response probability and the selected one. The simulation tests a single abrupt reversal.

## Reproduce

From this directory in a fresh Python 3.12 environment:

```sh
python -m pip install numpy==2.5.5 scikit-learn==1.9.1
python inkshift.py
python pulsewatch.py
python dispatch.py
```

All data is bundled or generated locally. The scripts print comparisons directly and require no API keys.
