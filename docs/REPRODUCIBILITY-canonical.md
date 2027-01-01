# ProfileControl canonical verification bundle

## Contents and scope

This bundle combines the archived Regime I–III Krawczyk certificate payloads and exact replay implementation with the archived Regime IV–VI analytic verifier, the conditional Lean skeleton, and the three independently added low/intermediate/high-regime Python verifiers.

The source archive used for the Krawczyk records is identified by SHA-256 \`c18f74ec98d319e6e2d1445d186aedeacf476951b9a72203de882ed9be59ee6f\`. The three standalone verifier scripts are included with their hashes in \`SHA256SUMS.canonical.txt\`.

## Environment

The archived \`requirements.txt\` pins NumPy 1.26.4, SciPy 1.13.0, and SymPy 1.13.2. Install with:

\`\`\`bash
python -m pip install -r requirements.txt
\`\`\`

## Replay

Run the analytic and branch checks:

\`\`\`bash
python verify_analytic.py
python verify_profilecontrol_low_regime.py
python verify_profilecontrol_intermediate_branch.py
python verify_profilecontrol_high_regimes.py
\`\`\`

Replay the exact Krawczyk records one stage per process (this bounds runtime and memory):

\`\`\`bash
python replay_stages_individually.py I1
python replay_stages_individually.py I2
python replay_stages_individually.py II
python replay_stages_individually.py III
\`\`\`

The recorded stage totals are I1: 210, I2: 210, II: 171, III: 22 (613 total). These passed in the earlier stage-by-stage replay. The one-shot orchestration timed out; a later combined rerun also exceeded the execution limit, so the combined run is not marked as passing. The stage-specific command is supplied to reproduce bounded runs.

The replay uses exact \`fractions.Fraction\` arithmetic for stored rational data; float summary fields are not proof evidence.

## Lean status

\`ProfileControl.lean\` is a conditional skeleton. It has not been compiled in this environment. \`Certificate.identity\` remains an explicit structure field; it is not yet proved from the displayed \`phi\` formula. No \`sorry\`/\`admit\` proof term was found by source scan, but that is not a build result. No pinned Lean toolchain or Lake project file is included in the source archive.

## Mathematical scope

The low-load formula is verified on \`[0, Gamma0]\`; the archived Regime I–III certificates cover their stated branch tube through the alpha-zero endpoint; the analytic verifier checks its declared Regime IV–VI identities and signs. This combined evidence is not yet a single Lean theorem or a stitched global primal-dual certificate for every \`Gamma\`.

Global weak concavity follows independently from convexity of the feasible family and linearity of the objective. Strict concavity on the full domain is false because the value function is affine on \`[0, 1/8]\`.
