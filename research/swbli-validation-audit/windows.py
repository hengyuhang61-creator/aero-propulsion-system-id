import csv
import collections

import numpy as np

WIDTHS = (2, 3, 4, 5, 6, 8)


def wclass(w):
    for c in WIDTHS:
        if abs(w - c) < 0.05:
            return c
    return None


# ---------------------------------------------------------------- Mach 2.5 ---
def mach25(votes_file):
    units = collections.defaultdict(list)
    with open(votes_file, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            units[(float(r["station"]), r["solver"])].append(
                (float(r["width"]), r["pref_B"]))
    out = []
    for (x, solver), rows in sorted(units.items()):
        ref = collections.Counter(p for _, p in rows).most_common(1)[0][0]
        by_w = collections.defaultdict(lambda: [0, 0])
        for w, p in rows:
            c = wclass(w)
            if c is None:
                continue
            by_w[c][1] += 1
            if p == ref:
                by_w[c][0] += 1
        disagree = [w for w, p in rows if p != ref]
        out.append(dict(
            case="M2.5", unit=f"x{x:g}/{solver}", n_windows=len(rows),
            ref_verdict=ref, frac_agree=1 - len(disagree) / len(rows),
            by_width={c: (by_w[c][0] / by_w[c][1] if by_w[c][1] else None) for c in WIDTHS},
            w_rev_max=max(disagree) if disagree else None,
            definition_flip="",
        ))
    return out


# --------------------------------------------------------------- Mach 2.05 ---
def load(path):
    d = collections.defaultdict(dict)
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            d[float(row["target_x_mm"])][round(float(row["y_mm"]), 4)] = float(row["U_m_s"])
    return d


def mach205(piv, sa, sst):
    out = []
    for x in sorted(piv):
        keep = [k for k in sorted(piv[x]) if k in sa[x] and k in sst[x]]
        y = np.array(keep)
        up = np.array([piv[x][k] for k in keep])
        a_sa = np.array([sa[x][k] for k in keep])
        a_st = np.array([sst[x][k] for k in keep])
        n = len(y)

        def verdict(i, j, metric):
            sl = slice(i, j + 1)
            dy = y[sl]
            w = dy[-1] - dy[0]
            if metric == "bias":
                b_sa = np.trapezoid((a_sa - up)[sl], dy) / w
                b_st = np.trapezoid((a_st - up)[sl], dy) / w
                return "SST" if abs(b_st) < abs(b_sa) else "SA"
            e_sa = np.trapezoid(np.abs(a_sa - up)[sl], dy) / w
            e_st = np.trapezoid(np.abs(a_st - up)[sl], dy) / w
            return "SST" if e_st < e_sa else "SA"

        ref = verdict(0, n - 1, "bias")
        ref_mae = verdict(0, n - 1, "mae")
        by_w = collections.defaultdict(lambda: [0, 0])
        disagree = []
        ntot = 0
        for i in range(n):
            for j in range(i + 1, n):
                w = y[j] - y[i]
                if w < 2.0 - 1e-9 or j - i + 1 < 3:
                    continue
                ntot += 1
                v = verdict(i, j, "bias")
                c = min(WIDTHS, key=lambda c: abs(c - w))
                if abs(c - w) <= 0.5:
                    by_w[c][1] += 1
                    if v == ref:
                        by_w[c][0] += 1
                if v != ref:
                    disagree.append(w)
        out.append(dict(
            case="M2.05", unit=f"x{x:g}", n_windows=ntot, ref_verdict=ref,
            frac_agree=1 - len(disagree) / ntot,
            by_width={c: (by_w[c][0] / by_w[c][1] if by_w[c][1] else None) for c in WIDTHS},
            w_rev_max=max(disagree) if disagree else None,
            definition_flip="yes" if ref != ref_mae else "no",
            ref_verdict_mae=ref_mae, y_support=[float(y[0]), float(y[-1])],
        ))
    return out
