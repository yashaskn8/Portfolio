"""Offline consistency check of the exact public candidate report, not engine or dataset execution."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path

REPORT = "af22cf439b476586b71a8744ff97e3e60b27393c4dad51d3df9cc4833c6b9a16"
MANIFEST = "d568415e69b5dbf96a857c0f41c099fe3e497df4d77961be37019afac0eb78c6"
CANDIDATE = "opsblaze_causal_v2_frozen_candidate"


def counts(rows):
    ranks = [row["rank"] for row in rows]
    return {"cases": len(rows),
            **{f"top{k}": sum(rank <= k for rank in ranks) for k in (1, 3, 5)},
            "mrr": sum(1 / rank for rank in ranks) / len(rows)}


def check_reported(summary, reported, *, aggregate=False):
    """Check exact counts and reported four-decimal rates, not the other algorithms."""
    n = summary["cases"]
    if type(reported["cases"]) is not int or type(reported["top1_hits"]) is not int or reported["cases"] != n or reported["top1_hits"] != summary["top1"]:
        raise ValueError("Reported candidate count mismatch")
    if aggregate and (type(reported["top3_hits"]) is not int or reported["top3_hits"] != summary["top3"]):
        raise ValueError("Reported candidate top-3 count mismatch")
    rates = {"top1": summary["top1"] / n, "top3": summary["top3"] / n, "mrr": summary["mrr"]}
    if aggregate:
        rates["top5"] = summary["top5"] / n
    for name, value in rates.items():
        published = reported[name]
        if type(published) not in (float, int) or not math.isclose(published, value, rel_tol=0, abs_tol=0.000050000001):
            raise ValueError(f"Reported candidate {name} rate mismatch")


def summarize(report, manifest):
    """Check consistency of the published row population, declarations and rounded summaries."""
    rows = report["per_case_candidate_details"]
    n = len(rows)
    if not n or type(manifest["total_preregistered_cases"]) is not int or n != manifest["total_preregistered_cases"] or len({r["case_id"] for r in rows}) != n:
        raise ValueError("Unexpected case population or duplicate IDs")
    # This pinned candidate report contains only entries with an observed candidate rank.
    # Reject unsupported/missing-root representations rather than silently count them as hits.
    for row in rows:
        rank, size = row["rank"], row["candidate_count"]
        if (type(rank) is not int or type(size) is not int or not 1 <= rank <= size
                or row["in_candidates"] is not True):
            raise ValueError("Unexpected observed candidate rank or membership")
        if any(not isinstance(row[key], str) or not row[key] for key in ("case_id", "system", "date", "fault")):
            raise ValueError("Unexpected empty row identity or grouping label")
    actual = Counter((r["system"], r["date"]) for r in rows)
    expected = set()
    for part in manifest["preregistered_partitions"]:
        system, dates = part["system"], part["dates"]
        keys = {(system, date) for date in dates}
        if not keys or len(keys) != len(dates) or expected & keys:
            raise ValueError("Duplicate or empty declared partition")
        expected |= keys
        if type(part["expected_cases"]) is not int or sum(actual[key] for key in keys) != part["expected_cases"]:
            raise ValueError("Declared system population mismatch")
    if set(actual) != expected:
        raise ValueError("Declared system/date coverage mismatch")
    provenance = report["provenance"]
    partition_counts = {f"{s}/{d}": actual[s, d] for s, d in sorted(actual)}
    if set(provenance) != set(partition_counts) or any(
            type(provenance[key]["cases_extracted"]) is not int or provenance[key]["cases_extracted"] != value for key, value in partition_counts.items()):
        raise ValueError("Reported extraction provenance mismatch")
    groups = {}
    for field in ("system", "fault"):
        buckets = defaultdict(list)
        for row in rows:
            buckets[row[field]].append(row)
        groups[field] = {label: counts(group) for label, group in sorted(buckets.items())}
    aggregate = counts(rows)
    recorded = report["results_by_algorithm"][CANDIDATE]
    check_reported(aggregate, recorded, aggregate=True)
    for field, summaries in groups.items():
        reported = recorded["by_" + field]
        if set(reported) != set(summaries):
            raise ValueError(f"Reported candidate {field} group mismatch")
        for label, summary in summaries.items():
            check_reported(summary, reported[label])
    return {"candidate_unique_rows": n, "top1": aggregate["top1"], "top3": aggregate["top3"], "top5": aggregate["top5"],
            "first_rank_misses": n-aggregate["top1"], "outside_top5": n-aggregate["top5"],
            "mean_reciprocal_rank": aggregate["mrr"], "partitions": partition_counts,
            "by_system": groups["system"], "by_fault": groups["fault"]}


def recount(report_bytes, manifest_bytes):
    if hashlib.sha256(report_bytes).hexdigest() != REPORT or hashlib.sha256(manifest_bytes).hexdigest() != MANIFEST:
        raise ValueError("Input file does not match the published pinned artifact")
    report, manifest = json.loads(report_bytes), json.loads(manifest_bytes)
    if report["manifest_sha256"] != MANIFEST:
        raise ValueError("Manifest receipt mismatch")
    if manifest["total_preregistered_cases"] != 43:
        raise ValueError("Unexpected pinned population")
    return {**summarize(report, manifest), "manifest_sha256": MANIFEST,
            "scope": "Pinned candidate-row arithmetic and internal report/manifest/provenance consistency only; incumbent aggregate not replayed, no engine or dataset execution, original dataset completeness or independent holdout not established"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    print(json.dumps(recount(args.report.read_bytes(), args.manifest.read_bytes()), indent=2))
