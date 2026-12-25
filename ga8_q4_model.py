import json
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds

INSTANCE = "FG-7FA9AFB047"

costs = {
    "J1":  [13, 13, 9, 7, 7, 3],
    "J2":  [7, 12, 8, 12, 3, 12],
    "J3":  [7, 9, 1, 11, 12, 10],
    "J4":  [12, 11, 10, 10, 13, 1],
    "J5":  [13, 1, 7, 7, 8, 11],
    "J6":  [11, 10, 1, 10, 8, 11],
    "J7":  [7, 2, 13, 8, 8, 9],
    "J8":  [11, 10, 2, 1, 8, 11],
    "J9":  [8, 1, 9, 10, 13, 13],
    "J10": [3, 8, 12, 12, 9, 11],
    "J11": [12, 13, 12, 13, 1, 12],
    "J12": [8, 9, 9, 1, 11, 7],
    "J13": [3, 8, 9, 9, 13, 13],
    "J14": [8, 12, 12, 1, 7, 10],
    "J15": [9, 9, 11, 1, 11, 8],
    "J16": [10, 13, 10, 1, 12, 10],
    "J17": [3, 12, 13, 11, 12, 11],
    "J18": [12, 12, 12, 7, 13, 3],
}

allowed = {
    "J1":  ["M1", "M3", "M6"],
    "J2":  ["M1", "M5"],
    "J3":  ["M1", "M3", "M6"],
    "J4":  ["M1", "M4", "M5", "M6"],
    "J5":  ["M2", "M5"],
    "J6":  ["M1", "M3", "M4", "M5"],
    "J7":  ["M2", "M4", "M6"],
    "J8":  ["M3", "M4"],
    "J9":  ["M2", "M4", "M5"],
    "J10": ["M1", "M3", "M4"],
    "J11": ["M5", "M6"],
    "J12": ["M1", "M4"],
    "J13": ["M1", "M2", "M3", "M6"],
    "J14": ["M4", "M6"],
    "J15": ["M3", "M4"],
    "J16": ["M3", "M4"],
    "J17": ["M1", "M2", "M3"],
    "J18": ["M2", "M4", "M5", "M6"],
}

jobs = [f"J{i}" for i in range(1, 19)]
lines = [f"M{m}" for m in range(1, 7)]
nJ, nM = len(jobs), len(lines)

c = np.zeros(nJ * nM)
ub = np.zeros(nJ * nM)
for j, jn in enumerate(jobs):
    for m, mn in enumerate(lines):
        c[j * nM + m] = costs[jn][m]
        ub[j * nM + m] = 1.0 if mn in allowed[jn] else 0.0

A_rows, lb_rows, ub_rows = [], [], []
for j in range(nJ):
    row = np.zeros(nJ * nM)
    row[j * nM : (j + 1) * nM] = 1
    A_rows.append(row); lb_rows.append(1); ub_rows.append(1)

for m in range(nM):
    row = np.zeros(nJ * nM)
    for j in range(nJ):
        row[j * nM + m] = 1
    A_rows.append(row)
    lb_rows.append(3 if m == 0 else 0)
    ub_rows.append(3 if m == 0 else 4)

for a, b in [("J4", "J9"), ("J12", "J5"), ("J12", "J7"), ("J13", "J6"), ("J14", "J2")]:
    ja, jb = jobs.index(a), jobs.index(b)
    for m in range(nM):
        row = np.zeros(nJ * nM)
        row[ja * nM + m] = 1
        row[jb * nM + m] = 1
        A_rows.append(row); lb_rows.append(0); ub_rows.append(1)

for a, b in [("J10", "J16"), ("J3", "J11"), ("J6", "J18"), ("J10", "J7")]:
    ja, jb = jobs.index(a), jobs.index(b)
    row = np.zeros(nJ * nM)
    for m in range(nM):
        row[ja * nM + m] = m + 1
        row[jb * nM + m] = -(m + 1)
    A_rows.append(row); lb_rows.append(-100); ub_rows.append(-1)

res = milp(c=c, integrality=np.ones(nJ * nM), bounds=Bounds(np.zeros(nJ * nM), ub), constraints=LinearConstraint(np.array(A_rows), lb_rows, ub_rows))
assignment = {jn: lines[m] for j, jn in enumerate(jobs) for m in range(nM) if round(res.x[j * nM + m]) == 1}
print(json.dumps({"instance": INSTANCE, "objective": int(round(res.fun)), "assignment": assignment}, indent=2))
