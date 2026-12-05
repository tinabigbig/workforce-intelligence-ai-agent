"""Deterministic synthetic worker-month snapshots; no personal or employer data."""
import random
from pathlib import Path
import duckdb

REGIONS = ("Americas", "EMEA", "APAC")
DEPARTMENTS = ("Engineering", "Operations", "Support", "Marketing")
VENDORS = ("Atlas", "Beacon", "Cedar", "Delta")
MONTHS = tuple(f"2025-{m:02d}" for m in range(1, 13))
SCHEMA = """worker_id VARCHAR, month VARCHAR, region VARCHAR, department VARCHAR,
vendor VARCHAR, hours DOUBLE, rate DOUBLE, budget DOUBLE, completed DOUBLE,
contract_end VARCHAR"""

def rows(seed=42, workers=180):
    rng = random.Random(seed)
    result = []
    for i in range(workers):
        region, dept, vendor = rng.choice(REGIONS), rng.choice(DEPARTMENTS), rng.choice(VENDORS)
        rate = rng.randint(35, 100)
        start, end = rng.randint(1, 4), rng.randint(9, 12)
        for m in range(start, end + 1):
            hours = rng.randint(100, 180)
            budget = float(150 * rate)
            completed = round(hours * rng.uniform(.5, 1.5), 2)
            result.append((f"W{i:04d}", f"2025-{m:02d}", region, dept, vendor,
                           float(hours), float(rate), budget, completed, f"2025-{end:02d}"))
    return result

def build_database(path="workforce.duckdb"):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(path)) as con:
        con.execute(f"CREATE OR REPLACE TABLE workforce ({SCHEMA})")
        con.executemany("INSERT INTO workforce VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", rows())
    return path

if __name__ == "__main__":
    print(build_database())
