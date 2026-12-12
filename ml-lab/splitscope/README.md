# SplitScope

[Open the simulator](https://splitscope-rohan.gauzyshell1.chatgpt.site) · [Model](model.js) · [Regression checks](check.cjs)

A test set can contain new rows from familiar equipment. What happens when **the equipment itself** is new?

![Synthetic motor evaluation at seed 42](example.png)

## Reproduce it

Open `index.html` beside `model.js` in a browser. No installation, uploads or external data required. At seed 42 and noise ±0.04, switch from one reading per motor to 20 unseen motors. Choose **Inspect first error**. Test row 11 belongs to healthy motor M003. Its nearest training example is row 264 from faulty motor M053. Choose **Run 100 seeds** for the paired comparison, or export the 200 predictions for the selected seed.

| Test question | Shared motors | Seed 42 | Mean over seeds 1–100 |
| --- | ---: | ---: | ---: |
| Another reading from each familiar motor | 100 | 100/100 | 99.84% |
| All readings from 20 unseen motors | 0 | 64/100 | 57.56% |

Each scenario uses 500 synthetic readings. Both splits have 400 training rows and 100 test rows, with 50 test readings per class. The observations in the two test sets differ. The mean accuracy gap of 42.28 percentage points describes this generator and noise setting.

## How it works

A seeded generator assigns a stable four-dimensional signature to each of 100 motors. Half are marked faulty and have 0.25 added to their first feature. Five readings per motor receive independent uniform noise. A one-nearest-neighbor classifier copies the label of the closest training row by Euclidean distance, resolving ties by row order. It never reads the motor ID or test label as an input.

The first protocol holds out one randomly chosen reading per motor. The second holds out ten entire motors per class. A familiar motor can be easy to recognize because repeated measurements cluster around its signature. If deployment involves unseen motors, a reading-level split can be misleading. If deployment involves monitoring the same machines, that split may answer a useful question.

## Checks and limits

Run `node check.cjs` using Node.js. The tests check split membership, class counts, overlap, deterministic scores and the 100-seed totals. At seed 42 they also recompute nearest distances independently using Math.hypot.

This is a synthetic teaching experiment built with AI assistance. Fault status is fixed per motor. There is no time drift, and the unseen-motor test contains only 20 independent machines per seed. Results do not estimate performance on real equipment.
