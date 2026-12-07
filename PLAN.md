# HackQuest 2026 Bittensor Global Hackathon — Track 2 Plan & Log

- Event: https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon
- Track: Track 2 — Developer Tools & Infrastructure (pool $3,000: 1st $1,500, 2nd $1,000, 5× $100 community)
- Deadline: **2027-01-12 23:59 UTC+8**
- Project: **YumaSim** — offline incentive-mechanism simulator for Bittensor subnets
- Rules honoured: no entry fee, no staking, no real TAO spent; fully offline prototype; registration + final submission are Ernest's gates.

## Judging criteria — findings (2026-12-07)

- The event main page lists overall weights: incentive mechanism design 30%,
  technical execution 25%, market relevance 15%, Bittensor suitability 10%,
  scalability/economic sustainability 10%, go-to-market 10%.
- The main page says per-track criteria live on a separate "Judging page".
  Attempts to fetch it on 2026-12-07: `/judging` path returns HackQuest
  "Page Not Found"; the `?tab=judging` SPA route returns no extractable text
  via the fetch tool. **Track-2-specific criteria could not be retrieved** —
  the build proceeds on the overall criteria (to be re-checked in the live
  browser before submission).
- Track 2 example ideas on the main page include "Testing frameworks:
  Simulate network conditions locally to stress-test miners, validators,
  and edge cases" — YumaSim sits squarely in that listed category.
- Collision check: "SubnetScope" (subnet anomaly-detection, submitted
  Dec 4 per dev.to) occupies live monitoring/anomaly detection. YumaSim is
  an offline, pre-launch design-time simulator — different category
  (testing framework, not monitoring). No collision.

## Concept decision (2026-12-07)

Chosen: **incentive-mechanism simulator** (validates the candidate
direction). Rationale:
- Directly serves the heaviest judging criterion (incentive mechanism
  design, 30%) — the tool's output *is* evidence about mechanism
  robustness against gaming/collusion/adversarial behaviour.
- Matches a Track 2 example category verbatim (testing frameworks /
  local simulation / stress-test).
- Differentiated from the known Track 2 entry (live anomaly monitoring).
- Buildable and verifiable offline in pure Python; demo fits in <3 min.

## Build log

### 2026-12-07 — v0.1.0 prototype
- Package `yumasim` (pure stdlib, Python ≥3.10): engine (Yuma clipping via
  stake-weighted median, incentive EMA, bonds/dividends, 41/41/18 split),
  strategies (honest / copier / cartel / lazy), 4 scenarios, metrics
  (quality correlation, top-quartile share, Gini, attacker/copier share),
  CLI (`list` / `run` / `compare`, `--json` export).
- Tests: 14 unittest tests — **all pass** (`python3 -m unittest discover -s tests` → OK).
  One assertion calibrated during development: honest top-quartile share is
  0.357 for seed 42 (uniform-random benchmark is 0.25); test floor set to 0.30.
- Packaging verified: `pip install .` into a clean venv succeeds and the
  `yumasim` console script runs.
- Real run output (seed 42, 30 epochs):
  - honest-baseline: correlation +1.000, top-quartile share 35.7%, Gini 0.196
  - sybil-flood: attacker share **8.5%** of miner emissions, Gini 0.371
  - weight-copying: copiers take **36.6%** of dividends, **0 evaluations**
    (honest validators: 3,600 evaluations)
  - validator-cartel: cartel miners capture **10.8%** of miner emissions,
    correlation drops to +0.909
- Docs: README.md (setup/usage/example output/fidelity limits), PITCH.md,
  DEMO.md (≤3-min storyboard). Local git repo initialised and committed.

## Submission checklist — remaining gates for Ernest

- [ ] **HackQuest registration**: register for the event and create the
      project entry (Track 2) under your account — agent cannot do this.
- [ ] **GitHub repo creation**: create an empty public repo (suggested
      name `yumasim`) under `lcclicheng` and give Baxter the URL — the
      local repo in ~/workspace/hackquest-bittensor is committed and
      ready to push; agent tokens cannot create repos.
- [ ] **Demo video**: record per DEMO.md (≤3 min terminal walkthrough)
      or ask Baxter to prep anything else needed; upload to the project.
- [ ] **Final submission** on HackQuest before 2027-01-12 23:59 UTC+8:
      project overview + Track 2, repo link, video link, pitch (PITCH.md).
- [ ] (Optional, pre-submit) Re-check the event Judging page in a live
      browser for Track-2-specific criteria and adjust emphasis if needed.
- [ ] Payout readiness (only if awarded): USDC wallet address + KYC are
      handled by Ernest at payout time.

## Possible v0.2 (if time before deadline)

- Registration churn + quality drift; `yumasim sweep` parameter sweeps
  across seeds; CSV export. Not required for submission.
