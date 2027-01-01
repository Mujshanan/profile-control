# Canonical source integrity audit

Audited 2027-01-01 against the extracted, SHA-256-verified canonical bundle.

The Git blob SHA-1 column is the Git object identifier returned by GitHub. The SHA-256 column is the byte-level digest from the canonical bundle manifest. Matching both identifies the imported file as the original archive bytes (GitHub UI character counts may differ from byte counts for Unicode files).

| Canonical source | Repository path | Bytes | SHA-256 | Git blob SHA-1 |
|---|---|---:|---|---|
| `certify_reduced.py` | `verification/certify_reduced.py` | 30,787 | `49b119225cbdd25285aac16680889074041572286ce0c3d30c5cd3aa1bb8eaa8` | `26460c8e3a05755b2ff55ad68e2be9318f698a79` |
| `certify_stages.py` | `verification/certify_stages.py` | 5,215 | `b8e151f2960e2f306e8c3d746d512a04804606517c39e6e78a23753c0a056203` | `6dd896575c1d407ceb9cc04bfa0789ab7a2d33ac` |
| `verify_analytic.py` | `verification/verify_analytic.py` | 11,506 | `490be649069fbe4bd12fdee5faef0607278c5fd0d5de4e6b36a2c9b98941cb7a` | `2f2a7191ef989f50ea40f470e4ab1baf1ccf2428` |
| `verify_profilecontrol_low_regime.py` | `verification/verify_profilecontrol_low_regime.py` | 5,723 | `274ffa6422a4daf781604fdb8e07ce3f2cd7d2de2abde1203b41c61a034e1a60` | `b63f70f339116ba185ced0d7694cb7160c2f48b8` |
| `verify_profilecontrol_intermediate_branch.py` | `verification/verify_profilecontrol_intermediate_branch.py` | 8,877 | `f6565c01e968b861afe5c0b381c41cbcd3a39979068c3048ca803033ad7ca80a` | `198921422a1244550072288b7ed8fc31c37c348f` |
| `verify_profilecontrol_high_regimes.py` | `verification/verify_profilecontrol_high_regimes.py` | 6,742 | `d502aa36346acb4091c6f65c48051012b0b3bfbbf3047316cbab285b1e3cf756` | `e597e5375362ff1f4e4f1e206499e32e3928f50c` |
| `replay_stages_individually.py` | `verification/replay_stages_individually.py` | 802 | `cb9b19436a34791d3e586a16d04fffff7cad707713bdd5f2750c1dc90de12d8f` | `2a8fe51ee3e73cb09bc0c93d04424e0c6cb6cc16` |
| `ProfileControl.lean` | `lean/ProfileControl.lean` | 9,907 | `1f171373e187773859fc130e03f55a21848193c49d0c6d877bdf42169a25c6cd` | `d23e580f41797303ff61fb5f0b6df708a76aafc0` |
| `requirements.txt` | `requirements.txt` | 42 | `cd453955cf0a35fa87866459f41773c990faaed291b74210da129e18569f4278` | `371d23513797375a698ef1937eb62c60c88be02d` |
| `README.md` (bundle copy) | `archive/package-README.md` | 2,647 | `547494d2aae4d6578a5c224ac480fe5640f0751e5f628fe5910a5f7465e7ce56` | `692dd915b2de0cf44c5d679a1c12aa207eae9e3a` |
| `REDUCTION.md` | `docs/REDUCTION-canonical.md` | 8,040 | `84a4ac2ff44b4249e3430f6c8bc0989a48b67c2423cc8a95bc96e73179a30036` | `971118f2d6ec8c7ad56143fd78ded49b125c2d9a` |
| `REPRODUCIBILITY.md` | `docs/REPRODUCIBILITY-canonical.md` | 2,701 | `aa6d7ecfcf548905cc5d6bbba5e2869974af095c2b6336adb68b950b44e6f776` | `96ab042b12f7beafc288a2fda1ffd9a70f933798` |
| `ProfileControl_README.txt` | `archive/ProfileControl_README.txt` | 1,305 | `3f0d89a245cd4798f0ef33a912a9e19a3c0f1998f6e2e507d721e67619e92e15` | `8bec5a4b8022b9eaca7cfbfa9b039a0e29c54762` |

## Not imported to this repository

The following files are byte-verified in the canonical Library ZIP but are not present in GitHub `main`:

- `replay_certificates.py` — 11,757 bytes; SHA-256 `27b3436f11a11f753984579607a21bbe14094d577a855324c50fa34ad3e0e444`.
- `cert_I1.json`, `cert_I2.json`, `cert_II.json`, and `cert_III.json` — full details in [payload inventory](../certificates/PAYLOAD-MANIFEST.md).

A non-identical replay-verifier copy was removed. The exact replay source and payloads remain available in the Library ZIP; no substitute or regenerated file is treated as canonical.

## Verification result

All 17 canonical manifest entries passed `sha256sum -c` after extraction. All eight bundle Python scripts passed `py_compile`. The four Krawczyk stages each passed exact stage-separated replay (613/613 total). The combined one-process replay timed out and is not marked PASS.
