# Archived Krawczyk payload inventory

The four exact certificate JSON payloads are present in the verified canonical Library bundle:

`/ProfileControl/profilecontrol-canonical-verification-bundle-2027-01-01.zip`

All four were extracted and passed the bundle's canonical SHA-256 manifest check on 2027-01-01. They were then replayed by the exact archived `replay_certificates.py` in stage-separated runs. They have **not** been imported into this GitHub repository because they are large binary/text payloads; do not interpret this inventory as files present under `certificates/`.

| Payload | Bytes | Records | SHA-256 |
|---|---:|---:|---|
| `cert_I1.json` | 22,319,172 | 210 | `774cf795cf75a2203b20c95118f0c97d9cc542d57885071ce9cc7e02d9a1557e` |
| `cert_I2.json` | 24,957,652 | 210 | `ebf392c3cb2a1996993c8d019a586efb4d8d2bb72e5a54abe56c0240bd206bb6` |
| `cert_II.json` | 13,369,811 | 171 | `1616a145b80f3f011318a0c8775bf1ccc1f31b16271bf1bdb345cb31125fa211` |
| `cert_III.json` | 701,283 | 22 | `203c73985abddcf2820e146a6d37c2d17d71f3925a41291339a5f17c0ec9f4b8` |

Total: 61,347,918 bytes and 613 records.

The exact archived replay source is 11,757 bytes with SHA-256:

`27b3436f11a11f753984579607a21bbe14094d577a855324c50fa34ad3e0e444`

It is also present in the verified bundle, but is not currently committed to this GitHub checkout. A non-identical draft was removed rather than misrepresented as canonical.

## Reproduction from the canonical bundle

After extracting the ZIP so that the files are together in one directory:

```bash
python -m pip install -r requirements.txt
python replay_stages_individually.py I1
python replay_stages_individually.py I2
python replay_stages_individually.py II
python replay_stages_individually.py III
```

Each stage command passed in the fresh 2027-01-01 replay. The combined `python replay_certificates.py` command timed out in the current execution window; the timeout does not negate the separately passing stage checks, but it is not a combined PASS.
