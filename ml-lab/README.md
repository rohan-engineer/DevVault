# ML Lab · What breaks when conditions change?

![ML Lab Four Failure-Mode Experiments](ml_lab_overview.png)


## Interactive browser projects

- [SplitScope](splitscope/) · [Open demo](https://splitscope-rohan.gauzyshell1.chatgpt.site) · Inspect individual errors and compare two evaluation protocols over 100 seeds.
- [ReviewBudget](reviewbudget/) · [Open demo](https://reviewbudget-rohan.gauzyshell1.chatgpt.site) · Compare three review queues on identical synthetic cases.
- [Gridloom](gridloom/) · [Watch the replay](gridloom/media/demo.webm) · Test a rolling forecast interval under simulated demand shocks.

## Python experiments

Five independent Python experiments. Each compares a baseline against a change in assumptions.

## [InkShift](inkshift.py) · One pixel changes everything

On 450 held-out scikit-learn digits, shifting images one pixel right dropped logistic regression accuracy from **96.22% to 40.89%**. Training with zero-padded horizontal translations restored shifted accuracy to **91.33%**, at a cost of 3.11 percentage points on centered digits. The split precedes augmentation. This measures a known perturbation on 8×8 images.

## [PulseWatch](pulsewatch.py) · When the baseline has a clock

A synthetic hourly traffic trace contains 40 days of training history and 20 days of evaluation with 20 injected spikes. At the 99th percentile of training residuals, hourly medians caught **18 of 20** spikes versus **5 of 20** for a global median. False alerts rose from 3 to 8. A team with limited review capacity should evaluate that cost before changing thresholds.

## [Dispatch](dispatch.py) · When yesterday's best choice stops working

Three simulated options swap response rates halfway through 3,000 decisions. Across 30 paired seeds, mean cumulative expected regret was **150.00** for rotation, **110.32** for Thompson sampling and **77.32** with discounted observations. Regret sums the gap between the best available response probability and the selected one. The simulation tests a single abrupt reversal.

## [QueueLab](queue_lab.py) · Who waits longest?

All three policies process the same 500 simulated jobs. A new job arrives every five time units. Each runtime estimate ranges from 40% to 160% of the actual duration.

| Scheduling policy | Mean wait | 95th percentile | Longest wait |
| --- | ---: | ---: | ---: |
| First come, first served | 56.174 | 100 | 115 |
| Shortest estimated job first | 22.000 | 41 | 1,637 |
| Shortest estimate with a waiting-time credit | 31.478 | 116 | 187 |

The shortest-job policy reduced both mean and 95th-percentile waits, yet one job waited over 14 times as long as the first-come baseline’s worst case. Subtracting one unit from each estimate for every eight units already spent waiting reduced that maximum to 187. These results describe one seeded workload. A different arrival rate or runtime distribution could change the ranking.

## [SearchLab](search_lab.py) · Can search recover a missing letter?

The query `pasword` shares character triples with `password`, including `pas` and `wor`. SearchLab compares cosine similarity over whole words and three-character sequences in a catalog of eight commands.

| First result matches intended command | Whole words | Character trigrams |
| --- | ---: | ---: |
| Clean queries | 8/8 | 8/8 |
| Handwritten typos | 0/8 | 8/8 |

The clean queries use the last word of each command. Some typos target the first word instead, so these are two distinct sets of examples. The small catalog leaves ambiguity between similar commands untested.

### When should search ask for clarification?

A user enters `schedule backup`. The catalog supports `schedule report` and `restore backup`. The first scores 0.600 and the second 0.422, so even a policy requiring a clear winner suggests the wrong action.

The [stress test](search_stress.py) evaluates 12 commands in six pairs that share a noun. Each command has three queries with the same target, one clean, one with the middle character of the verb deleted and one with two adjacent characters swapped. Six noun-only requests and six unsupported verb–noun combinations should go to review.

| Policy | Correct out of 36 answerable | Wrong command | Sent to review out of 36 | False suggestions out of 12 needing review |
| --- | ---: | ---: | ---: | ---: |
| Whole words | 24 | 12 | 0 | 12 |
| Character trigrams | 36 | 0 | 0 | 12 |
| Trigrams with thresholds | 26 | 0 | 10 | 2 |

The last policy requires a cosine score of at least **0.55** and a lead of at least **0.12** over the second match. It sends ties to review. The two baselines use the original ranker's reverse alphabetical tie-break. The thresholds kept all 12 clean matches, 8 of 12 deletions and 6 of 12 transpositions. The two false suggestions came from `report` and `schedule backup`.

**Try the offline report.** From `ml-lab/` with Python 3.10+, run the following commands and open `results.html` in a browser. Choose a fresh filename on subsequent runs. Select **Unsupported** and **Errors**, then raise the minimum score to 0.61 to see what happens to `schedule backup` and the totals.

```sh
python -m unittest -v test_search_stress
python search_stress.py --report results.html
```

The report lets you inspect all 48 cases and adjust the two thresholds without sending any queries to a server. The examples are synthetic and the thresholds are illustrative. Estimating performance for real users would require independent query logs with labeled intent.

## Reproduce

Run these commands from `ml-lab/`. QueueLab and SearchLab use only the Python 3.10+ standard library.

```sh
python queue_lab.py
python search_lab.py
```

For the other three experiments, use a fresh Python 3.12 environment.

```sh
python -m pip install numpy==2.5.5 scikit-learn==1.9.1
python inkshift.py
python pulsewatch.py
python dispatch.py
```

All data is bundled or generated locally. The scripts print comparisons directly and require no API keys.
