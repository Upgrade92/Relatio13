"""Reproduziert alle 769 Fenster in Testreihenfolge und prüft sie vor dem Export."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import encoder
import experiment

ROOT = Path(__file__).resolve().parent


def export(target):
    frozen = json.loads((ROOT/"run"/"freeze.json").read_text(encoding="utf-8"))
    data = experiment.build(encoder.encode())
    if [experiment.sha(s) for s, _ in data] != frozen["hashes_in_order"]:
        raise ValueError("Die Folgen weichen vom eingefrorenen Satz ab. Python-Version prüfen.")
    target.mkdir(exist_ok=False, parents=True)
    for i, (s, _) in enumerate(data, 1):
        (target/f"{i:04d}.bits").write_bytes(s.encode("ascii"))
    print(f"{len(data)} geprüfte Eingaben, je eine neutrale Datei pro Fall.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("target", type=Path)
    export(cli.parse_args().target)
