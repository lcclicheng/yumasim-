# Demo Video Storyboard — YumaSim (≤ 3 minutes)

Format: terminal screen recording with voiceover (or captions). All
commands run offline; total runtime of the commands themselves is under
5 seconds, so the video is paced by narration, not waiting.

| Time | Screen | Narration |
|---|---|---|
| 0:00–0:20 | Title slide: "YumaSim — stress-test your subnet's incentive mechanism before you launch." | "Every subnet launch is a bet that your incentive mechanism pays for quality. YumaSim lets you test that bet offline — before it costs real emissions." |
| 0:20–0:45 | Terminal: `yumasim list` | "YumaSim simulates a full subnet under Yuma Consensus — median clipping, bonds, dividends, the 41/41/18 split — and ships with an honest baseline plus three attacks." |
| 0:45–1:10 | `yumasim run honest-baseline` | "In the honest world, pay tracks quality almost perfectly: correlation 1.00, the top-quality quartile earns 35.7% of emissions. This is the reference every attack is measured against." |
| 1:10–1:45 | `yumasim compare sybil-flood` | "Now one operator floods the subnet with 12 junk Sybil miners — a third of all identities. Median clipping contains them, but they still drain 8.5% of miner emissions. That's the number you want *before* launch." |
| 1:45–2:20 | `yumasim compare weight-copying` | "Worse: three validators stop evaluating entirely and just copy consensus. They collect 36.6% of all validator dividends for zero work — because bonds reward alignment, and copiers are aligned by construction." |
| 2:20–2:45 | `yumasim compare validator-cartel` (scroll to delta) | "And when the three largest validators collude, they capture 10.8% of miner emissions for their own junk miners and drag quality correlation down to 0.91." |
| 2:45–3:00 | `python3 -m unittest discover -s tests` → OK; closing slide with repo URL | "Deterministic seeds, fourteen passing tests, zero dependencies. YumaSim: a wind tunnel for Bittensor incentive mechanisms. Code is open source — link below." |

Production notes:
- Record at 1080p, terminal font ≥ 16pt, dark theme.
- Pre-run each command once off-camera so output appears instantly.
- Captions on (many judges watch muted).
- Do not show any wallet, key, or account information — none is needed;
  the tool is fully offline.
