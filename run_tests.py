"""Run validation cases on labelled SYNTHETIC inputs plus the practice data."""
import csv, subprocess, sys, tempfile
from pathlib import Path

H = "sku,week,demand,on_hand,lead_time_days,unit_cost\n"
cases = [  # id, case, file content (None = practice data), expected output
    ("T01", "Normal input (practice data)", None, "OK: 160 rows, 8 SKUs, 160 missing SKU-weeks"),
    ("T02", "Normal input, synthetic gap at week 2", H + "S1,1,10,5,2,1\nS1,3,20,5,2,1\n",
     "OK: 2 rows, 1 SKUs, 1 missing SKU-weeks, total demand 30"),
    ("T03", "Empty input", "", "REJECTED: input file is empty"),
    ("T04", "Missing demand value", H + "S1,1,,5,2,1\n", "REJECTED: blank values found"),
    ("T05", "Constraint: negative demand", H + "S1,1,-4,5,2,1\n", "REJECTED: negative values in demand"),
    ("T06", "Constraint: duplicate sku-week", H + "S1,1,4,5,2,1\nS1,1,6,5,2,1\n", "REJECTED: duplicate sku-week rows"),
]
log, results = [], []
with tempfile.TemporaryDirectory() as tmp:
    for tid, name, content, expected in cases:
        src = Path("data/practice-data.csv")
        if content is not None:
            src = Path(tmp) / f"{tid}.csv"; src.write_text(content)
        r = subprocess.run([sys.executable, "profile_demand.py", str(src), str(Path(tmp) / tid)],
                           capture_output=True, text=True)
        seen = (r.stdout + r.stderr).strip()
        status = "PASS" if seen.startswith(expected) else "FAIL"
        results.append([tid, name, expected, seen, status, "tests/test_log.txt"])
        log.append(f"{tid} {name}\n  input: {'data/practice-data.csv' if content is None else repr(content)}\n  expected: {expected}\n  observed: {seen}\n  {status}\n")
with open("tests/validation.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["test_id","test_case","expected","observed","pass_fail","evidence"]); w.writerows(results)
Path("tests/test_log.txt").write_text("\n".join(log))
print("\n".join(log))
