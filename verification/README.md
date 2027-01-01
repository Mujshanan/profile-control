# Verification

This directory will contain standalone verifiers and reproducible replay commands. The exact `certify_reduced.py` engine, `certify_stages.py` staged generator, `verify_analytic.py`, the three standalone low/intermediate/high-regime verifiers, and `replay_stages_individually.py` are imported. Their SHA-256 values are in `SHA256SUMS.txt`. The canonical Lean skeleton is in `../lean/ProfileControl.lean`. The exact `replay_certificates.py` verifier and four certificate payloads remain absent from this checkout. Their original byte sizes and SHA-256 values are recorded in `../certificates/PAYLOAD-MANIFEST.md`. All four payloads remain in the verified canonical Library ZIP. The imported analytic and standalone verifiers passed from the extracted canonical bundle; this does not constitute a clean-checkout run from this GitHub repository.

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

The stage replay driver requires the core `replay_certificates.py` and certificate JSON inputs, which are not yet in this checkout. The low-load, intermediate-branch, high-regime, and analytic verifiers passed from the extracted canonical bundle and in GitHub Actions run #1. `py_compile` also passed for all eight Python scripts in the bundle. An attempted fresh stage replay passed I1 (210 records) but timed out during I2; the previous recorded stage-by-stage results remain I1 210/210, I2 210/210, II 171/171, III 22/22. The current stage-separated rerun passed I1 (210), I2 (210), II (171), and III (22), for 613/613 records. The one-process combined replay timed out. The fresh stage results are PASS; combined orchestration remains ABSTAIN / not completed.

A verifier is reproducible only when its inputs, dependencies, command, and expected outputs are recorded and the command succeeds from a clean checkout. Preserve timeout and failure records; never silently convert them into passes.
