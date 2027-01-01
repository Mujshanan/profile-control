# Verification

## Present in this checkout

The following canonical sources are imported and hash-checked:
- exact reduced-system interval engine: `certify_reduced.py`;
- staged Krawczyk generator: `certify_stages.py`;
- analytic Regime IV–VI verifier: `verify_analytic.py`;
- standalone low-load, intermediate-branch, and high-regime verifiers;
- stage-by-stage replay driver: `replay_stages_individually.py`.

Hashes are listed in `SHA256SUMS.txt`. The Lean skeleton is in `../lean/ProfileControl.lean`.

## Not present in this checkout

The exact `replay_certificates.py` source and the four certificate JSON payloads remain in the verified canonical Library ZIP. Their exact hashes and sizes are recorded in `../certificates/PAYLOAD-MANIFEST.md`. A non-identical replay-verifier copy was removed rather than retained as a purported canonical source.

## Current verification results

From the extracted canonical bundle:
- I1: 210/210 exact Krawczyk records passed.
- I2: 210/210 passed.
- II: 171/171 passed.
- III: 22/22 passed.
- Stage-separated total: **613/613 passed**.
- Combined `python replay_certificates.py`: timed out; status is ABSTAIN / not completed, not FAIL.
- `verify_analytic.py`: PASS.
- `verify_profilecontrol_low_regime.py`: PASS.
- `verify_profilecontrol_intermediate_branch.py`: PASS.
- `verify_profilecontrol_high_regimes.py`: PASS.
- `py_compile`: all eight Python scripts in the bundle passed.

The exact stage replay commands, from the extracted bundle directory, are:

```bash
python -m pip install -r requirements.txt
python replay_stages_individually.py I1
python replay_stages_individually.py I2
python replay_stages_individually.py II
python replay_stages_individually.py III
```

The GitHub Actions workflow independently checks out this repository, installs the pinned Python requirements, compiles the imported Python files, and runs the four standalone/analytic verifiers. [Run #5 passed](https://github.com/Mujshanan/profile-control/actions/runs/53163948275). This workflow does not run Krawczyk replay because the exact replay source and four JSON payloads are not in the checkout. It does not build Lean.

A clean checkout of the currently configured Python checks is verified. End-to-end reproduction of the Krawczyk payload replay from GitHub is not yet established.

