"""Compare scheduling policies on identical simulated jobs. Python 3.10+."""
from random import Random
from statistics import mean


def simulate(jobs, policy):
    pending = list(jobs)
    clock = 0
    waits = []
    while pending:
        clock = max(clock, min(job[0] for job in pending))
        ready = [job for job in pending if job[0] <= clock]
        if policy == "fifo":
            chosen = min(ready)
        else:
            def priority(job):
                arrival, _, estimate, _ = job
                credit = (clock - arrival) / 8 if policy == "aging" else 0
                return estimate - credit, arrival
            chosen = min(ready, key=priority)
        pending.remove(chosen)
        arrival, duration, _, _ = chosen
        waits.append(clock - arrival)
        clock += duration
    assert len(waits) == len(jobs) and min(waits) >= 0
    return mean(waits), sorted(waits)[int(.95 * len(waits)) - 1], max(waits)


if __name__ == "__main__":
    rng = Random(24)
    jobs = []
    for index in range(500):
        duration = rng.choice([1, 2, 3, 5, 15])
        jobs.append((index * 5, duration, duration * rng.uniform(.4, 1.6), index))
    for policy in ("fifo", "shortest", "aging"):
        print(policy, "mean, p95, max wait:", simulate(jobs, policy))
