# Verification

This directory will contain standalone verifiers and reproducible replay commands. The three standalone low/intermediate/high-regime verifiers and the stage-by-stage replay driver have been imported. Their hashes are in `SHA256SUMS.txt`. The exact certificate payloads and core Krawczyk generator/replay sources have not yet been migrated into this checkout.

Recorded commands from the canonical bundle are:

```bash
python -m pip install -r requirements.txt
python verify_profilecontrol_low_regime.py
python verify_profilecontrol_intermediate_branch.py
python verify_profilecontrol_high_regimes.py
python replay_stages_individually.py I1
python replay_stages_individually.py I2
python replay_stages_individually.py II
python replay_stages_individually.py III
```

The stage replay driver requires the core `replay_certificates.py` and certificate JSON inputs, which are not yet in this checkout. The three standalone verifiers have separate dependency/input requirements documented in the bundle README; they have not yet been rerun from this repository.

A verifier is reproducible only when its inputs, dependencies, command, and expected outputs are recorded and the command succeeds from a clean checkout. Preserve timeout and failure records; never silently convert them into passes.
