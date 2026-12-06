"""Compare adaptive allocation policies when response rates abruptly change."""
import numpy as np


def simulate(seed, policy):
    rng = np.random.default_rng(seed)
    rates = np.repeat([[.12, .06, .03], [.03, .06, .12]], 1500, axis=0)
    outcomes = rng.random(rates.shape) < rates
    successes = np.ones(3)
    failures = np.ones(3)
    regret = 0
    for step, probabilities in enumerate(rates):
        if policy == "rotation":
            arm = step % 3
        else:
            arm = rng.beta(successes, failures).argmax()
        regret += probabilities.max() - probabilities[arm]
        if policy == "discounted":
            successes = 1 + .995 * (successes - 1)
            failures = 1 + .995 * (failures - 1)
        successes[arm] += int(outcomes[step, arm])
        failures[arm] += int(not outcomes[step, arm])
    return regret


if __name__ == "__main__":
    for policy in ("rotation", "thompson", "discounted"):
        results = [simulate(seed, policy) for seed in range(30)]
        print(f"{policy}: mean regret {np.mean(results):.2f}, SD {np.std(results):.2f}")
