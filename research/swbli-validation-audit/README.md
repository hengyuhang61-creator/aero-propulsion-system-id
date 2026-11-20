# SWBLI validation audit

A one-dimensional CFD profile can earn zero RMS error while omitting the region that would test it. In the example below, the reference rises to a plateau and the submission stops at the start of that plateau. Endpoint clamping fills all eight missing values exactly. Only **13 of 21** reference samples have computational support.

Run `python audit.py` from this directory with Python 3.10+ and NumPy 2.x installed (`python -m pip install -r requirements.txt`). The script downloads three small, commit-pinned CSVs, checks their Git-blob content against SHA-256 digests and computes the following results. Network access is required.

```text
Plateau: clamped RMS=0, covered=13/21, full-profile validation=FAIL
 6 stations  SA   n=202  pooled MAE/Uinf=0.107263
 6 stations  SST  n=202  pooled MAE/Uinf=0.101615
10 stations  SA   n=348  pooled MAE/Uinf=0.093952
10 stations  SST  n=348  pooled MAE/Uinf=0.087436
M2.5 cone 2mm=0.808 3mm=0.813 4mm=0.805 5mm=0.795 6mm=0.787 8mm=0.747
M2.05 duct 2mm=0.629 3mm=0.622 4mm=0.610 5mm=0.614 6mm=0.616 8mm=0.654
Duct stations with different bias and MAE preferences: 4 / 10
```

![Profile coverage and window sensitivity](coverage-and-windows.svg)

## Two cases, two comparisons

**Mach 2.05 duct.** The SU2 archive compares SA and SST against NASA PIV at z = 21 mm for a 3 mm ceiling ramp. We match streamwise velocities at common station and wall-normal coordinates, then divide the pooled absolute error by 532 m/s. The six documented stations are −30, −10, 0, 10, 30 and 50 mm. They reproduce the README values. Giving each station equal weight instead gives 0.115000 and 0.110211. All ten exported stations still favor SST by pooled MAE. Changing the observable from absolute integrated signed bias to integrated absolute error reverses the full-profile preference at four stations. Signed errors can cancel across a profile. [Pinned source and case documentation](https://github.com/ofirnirr/SU2-SWBLI-Mach-2-RANS-Validation/tree/2b2be8c4e982af6e97542237aeaaf9da615707bd) · [Download URLs and checksums](sources.json)

**Mach 2.5 axisymmetric interaction.** The separate NASA TMR 16° cone case compares SA and SST-Vm radial profiles. The included original derived table contains 8,208 admissible window votes in 27 station/solver groups. The script recomputes agreement with each group's modal vote. For the duct the reference is the full-profile bias preference. Points in the figure average unit-level fractions within each case. Duct width bins accept the nearest nominal width within 0.5 mm; cone windows use the specified widths. These different reference definitions limit cross-case comparison. Increasing width does not guarantee monotonically increasing agreement. [SA archive](https://github.com/TMBWG/turbmodels/blob/20a39f549dbff988a6accc421ac84dafc4487695/sbli_tcfdve/sa/sa_data/sa_radial_profiles.zip) · [SST-Vm archive](https://github.com/TMBWG/turbmodels/blob/20a39f549dbff988a6accc421ac84dafc4487695/sbli_tcfdve/sstvm/sstvm_data/sstv_m_radial_profiles.zip) · [Original input hashes](cone-input-hashes.json)

## Reproduction limits

The duct results start from published velocity tables. A single refinement of the shipped Mach 2.05 coarse boundary-layer mesh matches the documented medium-grid point and cell counts and the exported bottom-wall x positions within 3.8 nanometres. The exact interior grid and solver solution have not been independently verified. The cone summary starts from derived window votes. The two cases establish sensitivity to the observable and sampling window within these archives. They do not establish a general turbulence-model ranking, a separation-length measurement, or a new physical law.

## Attribution and citation

Analysis and figure by hengyuhang61-creator. Cite *SWBLI validation audit* and pin the Git commit used for reproduction. The MIT license covers the original analysis, derived window table and figure. Upstream experimental and computational data retain their source terms. The script retrieves duct tables directly from the upstream repository.
