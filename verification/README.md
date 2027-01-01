# Verification

This directory will contain standalone verifiers and reproducible replay commands. The three standalone low/intermediate/high-regime verifiers and the stage-by-stage replay driver have been imported. Their hashes are in `SHA256SUMS.txt`. All three standalone verifiers were rerun successfully from the recovered canonical bundle in the current working environment. The exact certificate payloads and core Krawczyk generator/replay sources have not yet been migrated into this checkout. These results do not constitute a clean-checkout run from this GitHub repository.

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

The stage replay driver requires the core `replay_certificates.py` and certificate JSON inputs, which are not yet in this checkout. The three standalone verifiers passed from the extracted bundle. They have not yet been rerun from a clean checkout of this GitHub repository.

A verifier is reproducible only when its inputs, dependencies, command, and expected outputs are recorded and the command succeeds from a clean checkout. Preserve timeout and failure records; never silently convert them into passes.
