"""Validate saved cloud outputs; requires only Python 3.10+."""
from pathlib import Path
from decimal import Decimal
import csv
import json

ROOT = Path(__file__).resolve().parents[1]
def rows(name):
    with (ROOT / "evidence" / (name + ".csv")).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def keyed(records, key):
    result = {}
    for row in records:
        assert row[key] not in result, f"Duplicate {key}: {row[key]}"
        result[row[key]] = {k: Decimal(v) for k, v in row.items() if k != key}
    return result

def compare(suffix, key):
    aws, azure = (keyed(rows(f"{cloud}_{suffix}"), key) for cloud in ("aws", "azure"))
    assert aws.keys() == azure.keys(), f"Key mismatch: {suffix}"
    differences = []
    for k in aws:
        assert aws[k].keys() == azure[k].keys()
        for field in aws[k]:
            if aws[k][field] != azure[k][field]:
                differences.append({"key":k, "field":field, "aws":str(aws[k][field]), "azure":str(azure[k][field])})
    return {"rows":len(aws), "fields_per_row":len(next(iter(aws.values()))), "differences":differences}

def main():
    aws, azure = (rows(f"{cloud}_reconciliation")[0] for cloud in ("aws","azure"))
    assert aws == azure
    assert aws == {"ai4i_rows":"10000","ai4i_failures":"339","metropt_rows":"1516948","metropt_gold_days":"212"}
    quality=compare("gold_failure_by_quality","quality_type")
    daily=compare("gold_metropt_daily","event_date")
    checks={"quality":quality,"daily":daily,"totals":aws}
    print(json.dumps(checks,indent=2))
    assert not quality["differences"], "Quality output discrepancy"
    assert not daily["differences"], "Daily output discrepancy"
    assert sum(int(r["readings"]) for r in rows("aws_gold_metropt_daily")) == int(aws["metropt_rows"])
    assert sum(int(r["failure_report_day"]) for r in rows("aws_gold_metropt_daily")) == 7
    assert len(rows("aws_gold_metropt_daily")) == 212
    print("PASS: all exported fields match; counts and seven flagged dates verified.")

if __name__ == "__main__":
    main()
