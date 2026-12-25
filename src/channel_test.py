"""Ergänzung zum Hauptlauf. Jede einzelne Bitposition bis Modul XIII prüfen."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import time
from pathlib import Path

from decoder import decode


def check_range(args):
    bits, first, last = args
    baseline = decode(bits)
    if not baseline["accepted"]:
        raise ValueError("Referenz nicht angenommen")
    errors = []
    for pos in range(first, last):
        flip = "1" if bits[pos] == "0" else "0"
        result = decode(bits[:pos]+flip+bits[pos+1:])
        baseline["I"]["corrected_indices"] = [pos]
        if result != baseline:
            errors.append(pos)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--output", type=Path, default=Path("channel.json"))
    args = parser.parse_args()
    bits = (Path(__file__).resolve().parent/"run"/"signal.bits").read_bytes().decode("ascii")
    started = time.monotonic()
    size = 200
    batches = [(bits, i, min(len(bits), i+size)) for i in range(0, len(bits), size)]
    with concurrent.futures.ProcessPoolExecutor(args.workers) as executor:
        failed = [pos for batch in executor.map(check_range, batches) for pos in batch]
    report = {"one_flip_per_trial": True, "end_to_end_trials": len(bits),
              "identical_except_position": len(bits)-len(failed),
              "failed_indices_0_based": failed, "elapsed_s": time.monotonic()-started}
    blob = json.dumps(report, indent=2)+"\n"
    args.output.write_text(blob, encoding="utf-8")
    print(blob)
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
