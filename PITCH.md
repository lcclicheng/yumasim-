# YumaSim — Short Pitch

## Problem

Launching a Bittensor subnet means committing to an incentive mechanism
you cannot easily change afterwards. If the mechanism overpays low-quality
miners, free-riding validators, or a colluding stake bloc, the subnet
bleeds emissions until the market notices — and by then the damage is
priced in. Today, designers mostly reason about these failure modes on
paper or discover them live on mainnet. There is no lightweight,
offline way to *run* a mechanism against the attacks it will face.

## Product

YumaSim is an open-source, dependency-free Python simulator of a
Bittensor subnet running Yuma Consensus — stake-weighted median clipping,
incentive EMA, bonds/dividends, and the 41/41/18 emission split. A
designer picks a scenario (or writes one in a few lines of Python),
runs it in seconds, and gets hard numbers: how strongly pay tracks
quality, how unequal pay becomes, and exactly what share of emissions
each gaming strategy extracts.

Shipped scenarios demonstrate the point: a 12-identity Sybil flood
drains 8.5% of miner emissions despite median clipping; weight-copying
validators take 36.6% of dividends for zero evaluations; a top-3-stake
validator cartel captures 10.8% of miner emissions for its junk miners.

## Users

- **Subnet designers/owners** validating a mechanism before launch or
  before a parameter change (validator set size, stake distribution,
  tempo).
- **Validator operators** sanity-checking how dividend dynamics reward
  (or fail to reward) real evaluation work.
- **Researchers and educators** who need a runnable, hackable model of
  Yuma Consensus instead of a whitepaper.

## Why Bittensor

The tool is meaningless anywhere else: its entire value is fidelity to
Bittensor's specific consensus economics. Yuma clipping, bonds, and the
emission split are Bittensor-native mechanisms, and the attack catalogue
(Sybil miners, weight copying, validator cartels) comes straight from
Bittensor's own threat model. Every subnet launched on Bittensor is a
potential user.

## Differentiation

Live monitoring/analytics tools (including hackathon entries) observe
subnets that already exist. YumaSim works *before* launch and *before*
registration opens — it is a wind tunnel, not a dashboard. It is also
deliberately boring technology: pure Python stdlib, offline,
deterministic seeds, byte-for-byte reproducible results that a judge,
reviewer, or subnet team can verify independently.

## Go-to-market

1. Open-source release (MIT) targeting the subnet-builder community:
   HackQuest/DoraHacks visibility, Bittensor Discord, and subnet-owner
   forums, with the scenario findings above as launch content.
2. Scenario library growth: community-contributed attack strategies and
   mechanism variants (liquid alpha, registration churn, kappa tuning)
   turn the tool into shared infrastructure.
3. Longer term: a hosted "mechanism report" service for teams preparing
   a launch — same open core, paid convenience and review.

## Roadmap

- v0.2: registration/deregistration churn, miner quality drift, lazy
  validator scenario, CSV export.
- v0.3: liquid-alpha and kappa parameters; parameter sweep mode
  (`yumasim sweep`) for comparing mechanism variants across seeds.
- v0.4: optional read-only import of a real subnet's stake distribution
  from public chain data, to initialise simulations from reality.
