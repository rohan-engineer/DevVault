# Gridloom
An offline browser lab for testing electricity forecast uncertainty under demand shocks.

![Gridloom simulation](media/thumbnail.png)

[Desktop view](media/heatwave.png) · [Mobile view](media/mobile.png) · [Silent demo](media/demo.webm)

## Run
Open index.html in a modern browser. No build, account, dependencies or API keys are needed. The project uses HTML, CSS, JavaScript and Canvas. For local HTTP testing run `python -m http.server 8000 --bind 127.0.0.1` from this folder and open http://127.0.0.1:8000. Python is optional.

Choose Normal demand and compare it with Heatwave. Move the hour slider from 24 to 25, then to 32. Replay advances the visible series. The metrics below always summarize the entire 72-hour run. Use Target coverage to explore how conservatism changes interval width. Download CSV exports hours, point forecasts, actuals and both half-widths in MW. Reconstruct limits by subtracting and adding each half-width to the forecast.

## Why build this?
A planner can see a precise-looking demand curve and still have no idea how quickly its uncertainty estimate becomes unreliable after a sudden change. This demonstration holds the random noise and point forecast constant so a viewer can isolate the effect of a shock.

## Method
Seed 517 → 48 calibration residuals → fixed and trailing error quantiles → 72 sequential predictions → observed errors → coverage and width.

The seasonal baseline is a deterministic daily curve. The simulated residual adds three uniform draws, centers their sum and scales it by 13 MW. The selected percentage changes the baseline only for hours 25–48. The baseline itself never learns. Each band uses the ordered absolute error at one-based rank ceil(49 × target). The fixed calibration stays frozen. The rolling method computes bounds before incorporating the current observation and evicts the oldest residual. This avoids look-ahead. Each step sorts 48 errors, costing O(w log w) time for window size w. Calibration memory is O(w), with O(T) additional display history.

## Reproduce
Select Heatwave (+32%) and 90% target. Fixed coverage is 42/72 (58.3%) at 20.2 MW mean full width. Rolling coverage is 57/72 (79.2%) at 56.7 MW. The difference is 15 hours at a cost of about 36.5 MW extra mean width. Both fall short of 90%. The bands adapt to error magnitude and stay wide after the event ends. These are deterministic simulation results, with no claims about utility performance or trained model accuracy.

Run `node check.cjs` for numerical regression checks using only built-in Node modules. Browser checks performed in Chrome included CSV row count, replay/pause and a 390-pixel mobile viewport. The video uses a sequence of real browser captures, with selected hours shown at a faster pace.

## Scope
No uploads, storage, analytics or external requests. Controls support keyboard navigation, animation starts on request and the hour readout gives numeric bounds. The chart is supplemented by CSV and text. Screen-reader testing remains pending. This prototype assumes synthetic noise, immediate feedback and one shock. It cannot establish conditional coverage or reliability on real grids. Next experiments should use chronological splits on permitted grid data and measure interval score, asymmetric errors and delayed readings.

The motivation comes from research on coverage under [distribution shift](https://openreview.net/pdf?id=aJ3tiX1Tu4). This implementation is a simple rolling quantile comparison. It does not implement the paper's Wasserstein method.

## How long does a shock affect the range?

Run `node windows.cjs` to compare three trailing windows on the same observations at a 90% target. The browser uses 48 hours. This separate experiment changes only the interval calculation. It uses hours 49–72 so that every window can be reconstructed from observed errors.

| History | After a 32% shock · hits | Mean width | No shock · hits | Mean width |
| --- | ---: | ---: | ---: | ---: |
| 12 hours | 24/24 | 52.2 MW | 22/24 | 22.9 MW |
| 24 hours | 24/24 | 77.0 MW | 22/24 | 20.4 MW |
| 48 hours | 24/24 | 81.9 MW | 19/24 | 19.3 MW |

Short windows discard old errors sooner. They also change the order statistic. At 12 hours the 90% rule selects the largest error in the window. A single simulated run cannot tell us which window to deploy.

AI-assisted student prototype. The original [silent walkthrough](media/demo.webm) demonstrates the 48-hour browser configuration.
