"""
Consolidate per-university TSV files into a single dataset, then apply a
four-tier classification (Domain > Region/Period > Theme > Sub-theme) and
emit:
  - modules_raw.csv      every module row, lightly cleaned
  - classified.csv       same rows + 4-tier tags
  - frequency.csv        granular topic frequency across unis
  - frequency_by_tier.csv aggregate frequencies at each tier
  - dataset.json         the same data as JSON
The four-tier rules live in `classify.py` so they can be edited independently.
"""
from __future__ import annotations
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).parent
RAW = ROOT / "raw_per_uni"
OUT = ROOT


def read_tsv(path: Path):
    with path.open() as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            yield {k: (v or "").strip() for k, v in row.items()}


def slug_title(t: str) -> str:
    s = t.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    s = re.sub(r"\s+", " ", s)
    return s


def main():
    rows = []
    for tsv in sorted(RAW.glob("*.tsv")):
        for r in read_tsv(tsv):
            if not r.get("title"):
                continue
            rows.append(r)
    print(f"loaded {len(rows)} rows from {len(list(RAW.glob('*.tsv')))} unis")

    # write raw
    fieldnames = ["uni", "department", "level", "year", "code", "title", "summary", "status"]
    with (OUT / "modules_raw.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})

    # classify
    from classify import classify
    classified = []
    for r in rows:
        tier1, tier2, tier3, tier4 = classify(r["title"], r.get("summary", ""), r.get("department", ""))
        classified.append({**r, "tier1": tier1, "tier2": tier2, "tier3": tier3, "tier4": tier4})

    cf = fieldnames + ["tier1", "tier2", "tier3", "tier4"]
    with (OUT / "classified.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cf)
        w.writeheader()
        w.writerows(classified)

    # frequency at the granular (slugged-title) level — count distinct unis per topic
    granular = defaultdict(set)
    titles = {}
    for r in classified:
        key = slug_title(r["title"])
        granular[key].add(r["uni"])
        titles.setdefault(key, r["title"])
    granular_rows = sorted(
        ({"granular_topic": titles[k], "uni_count": len(v), "unis": ";".join(sorted(v))}
         for k, v in granular.items()),
        key=lambda x: (-x["uni_count"], x["granular_topic"]),
    )
    with (OUT / "frequency.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["granular_topic", "uni_count", "unis"])
        w.writeheader()
        w.writerows(granular_rows)

    # tiered frequencies
    def tier_freq(tier_keys):
        bucket = defaultdict(lambda: {"unis": set(), "modules": 0})
        for r in classified:
            key = tuple(r[k] for k in tier_keys)
            bucket[key]["unis"].add(r["uni"])
            bucket[key]["modules"] += 1
        return [
            {**dict(zip(tier_keys, k)), "uni_count": len(v["unis"]), "module_count": v["modules"]}
            for k, v in sorted(bucket.items(), key=lambda kv: -kv[1]["modules"])
        ]

    tier_outputs = {
        "freq_tier1.csv": tier_freq(["tier1"]),
        "freq_tier2.csv": tier_freq(["tier1", "tier2"]),
        "freq_tier3.csv": tier_freq(["tier1", "tier2", "tier3"]),
        "freq_tier4.csv": tier_freq(["tier1", "tier2", "tier3", "tier4"]),
    }
    for name, data in tier_outputs.items():
        if not data:
            continue
        with (OUT / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
            w.writeheader()
            w.writerows(data)

    # JSON dataset
    with (OUT / "dataset.json").open("w") as f:
        json.dump({"modules": classified, "frequency_granular": granular_rows}, f, indent=2)

    print("done.")
    print(f"  modules_raw.csv: {len(rows)} rows")
    print(f"  classified.csv:  {len(classified)} rows")
    print(f"  frequency.csv:   {len(granular_rows)} distinct granular topics")
    for name, data in tier_outputs.items():
        print(f"  {name}: {len(data)} groups")


if __name__ == "__main__":
    main()
