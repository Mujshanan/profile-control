#!/usr/bin/env python3
"""Replay one exact ProfileControl Krawczyk stage per invocation.

Run separately to bound execution time:
  python replay_stages_individually.py I1
  python replay_stages_individually.py I2
  python replay_stages_individually.py II
  python replay_stages_individually.py III
"""
import argparse
import replay_certificates as rc

parser = argparse.ArgumentParser()
parser.add_argument("stage", choices=("I1", "I2", "II", "III"))
args = parser.parse_args()
records, systems = rc.load_stage(args.stage)
total = 0
for group, value in records.items():
    rows = value if isinstance(value, list) else [value]
    for i, rec in enumerate(rows):
        rc.replay_record(rec, systems, f"{args.stage}:{group}[{i}]")
        total += 1
print(f"PASS {args.stage}: {total} exact records")
