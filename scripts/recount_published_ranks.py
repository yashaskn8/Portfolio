"""Offline arithmetic check of the exact public report; no engine or dataset execution."""
import argparse
import hashlib
import json
from pathlib import Path

REPORT = "af22cf439b476586b71a8744ff97e3e60b27393c4dad51d3df9cc4833c6b9a16"
MANIFEST = "d568415e69b5dbf96a857c0f41c099fe3e497df4d77961be37019afac0eb78c6"

def recount(report_bytes, manifest_bytes):
    if hashlib.sha256(report_bytes).hexdigest() != REPORT or hashlib.sha256(manifest_bytes).hexdigest() != MANIFEST:
        raise ValueError("Input file does not match the published pinned artifact")
    report = json.loads(report_bytes)
    if report["manifest_sha256"] != MANIFEST:
        raise ValueError("Manifest receipt mismatch")
    rows = report["per_case_candidate_details"]
    ranks = [row["rank"] for row in rows]
    if len(rows) != 43 or len({row["case_id"] for row in rows}) != 43 or any(type(rank) is not int or rank < 1 for rank in ranks):
        raise ValueError("Unexpected case population or ranks")
    counts = {f"top{k}": sum(rank <= k for rank in ranks) for k in (1, 3, 5)}
    return {"candidate_unique_rows": len(rows), **counts,
            "first_rank_misses": len(rows)-counts["top1"],
            "outside_top5": len(rows)-counts["top5"],
            "mean_reciprocal_rank": sum(1/rank for rank in ranks)/len(rows),
            "manifest_sha256": MANIFEST,
            "scope": "Published candidate-row arithmetic only; incumbent aggregate not replayed, no engine or dataset execution"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    print(json.dumps(recount(args.report.read_bytes(), args.manifest.read_bytes()), indent=2))
