# Profile-control code and certificates

This package contains the reduced alpha-parameterized certification code,
the generated Regime I-III certificate records, an exact replay verifier,
the asserting analytic Regime IV-VI verifier, the primal-dual reduction
note, and the conditional Lean skeleton.

## Files

- \`REDUCTION.md\` - primal-dual reduction theorem for Regimes I-VI and the
  exact scope of the certificates.
- \`certify_reduced.py\` - exact-rational interval/Krawczyk certification
  library; running it directly attempts the full reduced-branch
  certification and writes \`reduced_branch_certificate.json\`.
- \`certify_stages.py\` - staged driver used to generate the included JSON
  files.  Alpha endpoints/chunks are exact decimal rationals, so records
  tile with no floating-point slivers.
- \`cert_I1.json\`, \`cert_I2.json\` - Regime I and a_+=0 transition records.
- \`cert_II.json\` - Regime II and A=0 transition records.
- \`cert_III.json\` - Regime III and a_-=0 transition records.
- \`replay_certificates.py\` - exact replay verifier.  It reconstructs the
  systems from JSON metadata and recomputes Krawczyk inclusions, sign
  checks, derivative enclosures, alpha tiling, and transition matching
  from stored exact center/radii/Y/W data.
- \`verify_analytic.py\` - asserting symbolic and exact Bernstein-sign
  verifier for Regimes IV-VI, including endpoint lemmas at
  g=(sqrt(5)-1)/2 and mu*.
- \`ProfileControl.lean\` - Lean skeleton; see \`ProfileControl_README.txt\`.
- \`requirements.txt\` - pinned Python dependencies used for generation.

## Commands

\`\`\`bash
python -m pip install -r requirements.txt
python certify_stages.py I1
python certify_stages.py I2
python certify_stages.py II
python certify_stages.py III
python replay_certificates.py
python verify_analytic.py
\`\`\`

The staged commands overwrite the corresponding \`cert_*.json\` files.
\`certify_stages.py I2\` reads the \`cert_I1.json\` produced by stage I1 and
checks that it ends exactly at alpha=0.042.

## Status caveats

- Floating point proposes centers, radii, and preconditioners; inclusions,
  sign checks, derivative enclosures, and replay use exact rational
  arithmetic.  JSON records store exact Y, W, margins, check bounds, and
  derivative bounds; float fields are summaries only.
- The certificates cover Gamma>=Gamma0 (the alpha=0 endpoint value)
  through Gamma=3, plus Gamma>3 by reusing the mu=0 certificate.  The
  small-Gamma regime below Gamma0 is not included.
- \`ProfileControl.lean\` has not been compiled here and retains explicit
  hypotheses/obligations documented in \`ProfileControl_README.txt\`; it does
  not yet import the regime certificates.
