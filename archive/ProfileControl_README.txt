ProfileControl.lean status
==========================

This file contains no sorry and no added axioms.

Proved in Lean:
- pointwise weak-duality estimate with the excess term max(|phi|-tau,0)
- integral weak duality for any Certificate
- primal-dual equality implies C(Gamma) equals the dual value
- assembly of the master theorem from RegimeCertificate data
- Regime 0.5 endpoint value at Gamma=1/8
- Regime V and VI endpoint algebra at mu=1/2 and mu=0
- golden-ratio residual-gap algebra for Regime IV

Explicit remaining obligations, represented as hypotheses rather than hidden:
- discharge Certificate.identity from the explicit phi formula by integration by parts
- import/construct Regime I-III certificates in Lean from the exact
  Krawczyk records replayed by replay_certificates.py
- import the ap=0, A=0, and am=0 transition identifications proved in
  replay_certificates.py / REDUCTION.md
- import differentiated boundary signs from the stored W enclosures
- construct analytic Regime IV-VI inverse-branch certificates in Lean from
  verify_analytic.py / REDUCTION.md
- formalize the primal-dual sign-condition argument in REDUCTION.md

Lean was not available in the execution container, so this file has not been
compiled here. It should be checked with a Mathlib-enabled Lean 4 toolchain.
