# YumaSim — Bittensor Subnet Incentive Simulator

**Stress-test your subnet's incentive mechanism before you launch it.**

Every Bittensor subnet owner faces the same question: *will my incentive
mechanism actually pay for quality — and what happens when someone games
it?* On mainnet, finding out costs real emissions and real reputation.
YumaSim answers the question offline, in seconds, with reproducible
scenarios.

YumaSim is a testing framework (Track 2: Tools & Infrastructure) that
simulates a subnet running Yuma Consensus:

- validators set weights from noisy observations of miner quality;
- weights are **clipped at the stake-weighted median** (Yuma clipping);
- incentive is an EMA of the clipped, stake-weighted consensus;
- **bonds and dividends** reward validators whose weights align with
  realised incentive;
- emissions split **41% miners / 41% validators / 18% subnet owner**,
  as on Bittensor mainnet.

On top of that honest core, YumaSim injects the gaming strategies subnet
designers actually worry about — **Sybil miner floods, weight-copying
validators, and validator cartels** — and measures what they extract.

## Quick start

Requires Python ≥ 3.10. **No third-party dependencies** — standard
library only, fully offline, no chain access, no TAO.

```bash
git clone <this-repo> yumasim && cd yumasim
pip install .

yumasim list
yumasim run honest-baseline
yumasim compare sybil-flood
```

Or run without installing, from the repo root:

```bash
python3 -m yumasim compare validator-cartel --seed 42 --epochs 30
```

## Built-in scenarios

| Scenario | What it tests |
|---|---|
| `honest-baseline` | 24 honest miners, 8 honest validators. The reference run every attack is compared against. |
| `sybil-flood` | One operator adds 12 low-quality Sybil miners (quality 0.12). How much emission do they drain, and does median clipping contain it? |
| `weight-copying` | 3 of 8 validators free-ride: they copy last epoch's consensus instead of evaluating anyone. What dividends do they earn for zero work? |
| `validator-cartel` | The 3 largest-stake validators collude to boost 4 low-quality miners they secretly operate. How much can stake-weighted collusion capture? |

## Example output (real run, seed 42, 30 epochs)

```
$ yumasim compare weight-copying

Scenario: honest-baseline
  epochs=30  miners=24  validators=8
  quality<->emission correlation : +1.000   (1.0 = pay tracks quality perfectly)
  emissions to top-quality quartile:  35.7%
  miner emission Gini              : 0.196

Scenario: weight-copying
  epochs=30  miners=24  validators=8
  quality<->emission correlation : +0.998
  emissions to top-quality quartile:  34.5%
  miner emission Gini              : 0.182
  copier validator dividend share  :  36.6%   (evaluations performed: 0, honest validators: 3600)
```

Findings from the shipped scenarios (seed 42):

- **Sybil flood:** 12 junk identities (⅓ of the subnet) drain **8.5%** of
  miner emissions. Median clipping contains the attack — the Sybils earn
  far less than their identity share — but the drain is not zero.
- **Weight copying:** 3 copying validators collect **36.6% of all
  validator dividends while performing 0 evaluations** (honest validators
  performed 3,600). Bonds reward alignment with consensus, and copiers
  are aligned by construction — a real design tension to think about
  before launch.
- **Validator cartel:** the 3 largest validators capture **10.8%** of
  miner emissions for their 4 junk miners and drag the
  quality↔emission correlation from 1.000 to 0.909.

Every number is reproducible: same seed, same result, byte for byte.
Use `--json out.json` to export metrics for your own analysis.

## How to read the metrics

- **quality↔emission correlation** — Pearson correlation between miners'
  true quality and what they were paid. 1.0 means pay tracks quality
  perfectly; attacks push it down.
- **top-quartile share** — fraction of miner emissions captured by the
  25% highest-quality miners. Uniform-random pay would give 25%.
- **Gini** — inequality of miner pay. Attacks that flood or capture the
  mechanism push it up.
- **attacker / copier share** — the fraction of the emission pool the
  gaming strategy extracted. This is the number a subnet designer needs
  before choosing parameters (validator count, stake distribution,
  tempo, clipping behaviour).

## Writing your own scenarios

Scenarios are small Python builders (`yumasim/scenarios.py`): construct
`Miner`/`Validator` objects (a miner's `operator` field groups identities
owned by the same real actor), pick strategies (`honest`, `copier`,
`cartel`, `lazy`), and run `SubnetSim(...).run()`. See
`yumasim/strategies.py` for adding new gaming strategies.

## Model fidelity & limitations

YumaSim is a *design-time* model, not a chain replica. It implements the
mechanically decisive parts of Yuma Consensus (stake-weighted median
clipping, incentive EMA, bonds/dividends, 41/41/18 split) and simplifies
others: miner quality is a scalar, there is no registration/deregistration
churn, no kappa/consensus-threshold liquid-alpha dynamics, and stakes are
static. It is meant for comparing mechanism variants and attack
resistance, not for predicting exact mainnet payouts.

## Tests

```bash
python3 -m unittest discover -s tests -v   # 14 tests, stdlib only
```

## Project status & disclosure

Built from scratch during the 2026 Bittensor Global Hackathon
(HackQuest), Track 2 — Tools & Infrastructure. No pre-existing code.
License: MIT.
