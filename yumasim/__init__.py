"""YumaSim — an offline incentive-mechanism simulator for Bittensor subnets.

YumaSim lets subnet designers stress-test a subnet's incentive mechanism
*before* launch: it models miners, validators, Yuma-consensus-style
stake-weighted median clipping, bonds/dividends and the 41/41/18 emission
split, then subjects the mechanism to gaming strategies (Sybil miners,
weight-copying validators, validator cartels) under reproducible seeds.

Pure Python standard library. No network, no chain, no TAO required.
"""

__version__ = "0.1.0"

from .engine import SubnetSim, SimConfig
from .scenarios import SCENARIOS, build_scenario

__all__ = ["SubnetSim", "SimConfig", "SCENARIOS", "build_scenario", "__version__"]
