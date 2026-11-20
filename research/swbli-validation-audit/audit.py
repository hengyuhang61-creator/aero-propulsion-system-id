"""Recompute the profile and window summaries using pinned public inputs."""
import hashlib
import json
import tempfile
import urllib.request
from pathlib import Path
from statistics import mean

import numpy as np

from windows import WIDTHS, load, mach25, mach205

ROOT = Path(__file__).resolve().parent
SIX = {-30, -10, 0, 10, 30, 50}


def profiles(directory):
    tables = {}
    for name, source in json.loads((ROOT / "sources.json").read_text()).items():
        with urllib.request.urlopen(source["url"], timeout=60) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != source["sha256"]:
            raise ValueError(f"Source hash mismatch for {name}")
        path = directory / name
        path.write_bytes(data)
        key = name.split("_")[0]
        tables[key] = load(path)
    return tables["m205"], tables["SA"], tables["SST"]


def pooled_error(piv, model, stations):
    errors = [abs(values[y] - model[x][y]) for x, values in piv.items()
              if x in stations for y in values.keys() & model[x].keys()]
    return len(errors), mean(errors) / 532.0


def main():
    # Exact integer coordinates keep the plateau example free of rounding effects.
    y = np.arange(21)
    ref = np.minimum(y, 12) / 12
    computed_y = y[:13]
    clamped = np.interp(y, computed_y, ref[:13])
    covered = (y >= computed_y.min()) & (y <= computed_y.max())
    verdict = "PASS" if covered.all() and np.array_equal(clamped, ref) else "FAIL"
    rms = np.sqrt(np.mean((clamped - ref) ** 2))
    print(f"Plateau: clamped RMS={rms:g}, covered={covered.sum()}/{y.size}, full-profile validation={verdict}")
    with tempfile.TemporaryDirectory() as temp:
        piv, sa, sst = profiles(Path(temp))
    for stations in (SIX, set(piv)):
        for name, model in (("SA", sa), ("SST", sst)):
            n, mae = pooled_error(piv, model, stations)
            print(f"{len(stations):2} stations  {name:3}  n={n}  pooled MAE/Uinf={mae:.6f}")
    cone = mach25(ROOT / "cone-window-votes.csv")
    duct = mach205(piv, sa, sst)
    for name, rows in (("M2.5 cone", cone), ("M2.05 duct", duct)):
        print(name, " ".join(f"{w}mm={mean(r['by_width'][w] for r in rows if r['by_width'][w] is not None):.3f}"
                             for w in WIDTHS))
    print("Duct stations with different bias and MAE preferences:",
          sum(row["definition_flip"] == "yes" for row in duct), "/", len(duct))


if __name__ == "__main__":
    main()
