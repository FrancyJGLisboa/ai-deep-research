#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate research JSON files against fields.yaml definitions.

Checks:
  1. Field coverage — are all defined fields present?
  2. Provenance — does every field have a _meta entry?
  3. Confidence scoring — are scores 1-5 and calibrated?
  4. Source requirements — fields with confidence >= 4 must have sources.
  5. Freshness — are verified dates present?
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

DEFAULT_CATEGORY_MAPPING = {
    "basic_info": ["basic_info", "Basic Info"],
    "technical_features": ["technical_features", "technical_characteristics", "Technical Features"],
    "performance_metrics": ["performance_metrics", "performance", "Performance Metrics"],
    "milestone_significance": ["milestone_significance", "milestones", "Milestone Significance"],
    "business_info": ["business_info", "commercial_info", "Business Info"],
    "competition_ecosystem": ["competition_ecosystem", "competition", "Competition Ecosystem"],
    "history": ["history", "History"],
    "market_positioning": ["market_positioning", "market", "Market Positioning"],
}

_SKIP_KEYS = {"_source_file", "_meta", "_research_date", "uncertain"}


def build_category_mapping(fields_path=None):
    """Build category mapping dynamically from fields.yaml + defaults."""
    mapping = dict(DEFAULT_CATEGORY_MAPPING)
    if fields_path and fields_path.exists() and yaml is not None:
        with fields_path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f)
        # Extract category keys from fields.yaml
        if "fields" in data and isinstance(data["fields"], dict):
            for cat_key, cat_val in data["fields"].items():
                if cat_key not in mapping:
                    aliases = [cat_key]
                    if isinstance(cat_val, dict) and "description" in cat_val:
                        aliases.append(cat_val["description"])
                    mapping[cat_key] = aliases
        elif "field_categories" in data:
            for category in data["field_categories"]:
                if isinstance(category, dict):
                    cat_name = category.get("category", "")
                    if cat_name and cat_name not in mapping:
                        mapping[cat_name] = [cat_name]
    return mapping


def load_fields_yaml(fields_path):
    if yaml is None:
        print("[ERROR] pyyaml is required: pip install pyyaml")
        sys.exit(1)
    with fields_path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    items = []

    # Format 1: field_categories list — [{category: "X", fields: [...]}, ...]
    if "field_categories" in data:
        for category in data["field_categories"]:
            if isinstance(category, dict):
                cat_name = category.get("category", "Unknown")
                for field in category.get("fields", []):
                    if isinstance(field, dict):
                        items.append((field["name"], cat_name, field.get("required", False)))

    # Format 2: fields as dict of categories — {basic_info: {description: ..., fields: [...]}, ...}
    elif "fields" in data and isinstance(data["fields"], dict):
        for cat_key, cat_val in data["fields"].items():
            if isinstance(cat_val, dict) and "fields" in cat_val:
                cat_name = cat_val.get("description", cat_key)
                for field in cat_val["fields"]:
                    if isinstance(field, dict):
                        items.append((field["name"], cat_name, field.get("required", False)))

    # Format 3: fields as flat list — [{name: ..., description: ...}, ...]
    elif "fields" in data and isinstance(data["fields"], list):
        for field in data["fields"]:
            if isinstance(field, dict):
                items.append((field["name"], "General", field.get("required", False)))

    all_fields = {name for name, _, _ in items}
    required_fields = {name for name, _, required in items if required}
    field_categories = {name: category for name, category, _ in items}
    return all_fields, required_fields, field_categories


def extract_json_fields(data, category_mapping=None):
    category_mapping = DEFAULT_CATEGORY_MAPPING if category_mapping is None else category_mapping
    nested_keys = {k for keys in category_mapping.values() for k in keys}
    fields = set()
    stack = [(data, True)]
    while stack:
        obj, is_category_level = stack.pop()
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in _SKIP_KEYS:
                    continue
                if is_category_level and k in nested_keys:
                    if isinstance(v, dict):
                        stack.append((v, True))
                    continue
                fields.add(k)
        elif isinstance(obj, list):
            stack.extend((item, is_category_level) for item in obj if isinstance(item, dict))
    return fields


def validate_provenance(data):
    """Validate the _meta object for confidence, sources, and freshness."""
    meta = data.get("_meta", {})
    research_date = data.get("_research_date")
    issues = []
    stats = {
        "has_meta": bool(meta),
        "has_research_date": bool(research_date),
        "total_meta_fields": len(meta),
        "confidence_scores": [],
        "missing_meta": [],
        "missing_sources_high_conf": [],
        "missing_verified": [],
        "missing_queries": [],
        "low_confidence": [],  # confidence <= 2
    }

    if not meta:
        issues.append("CRITICAL: No _meta object found. Every field needs provenance tracking.")
        return issues, stats

    if not research_date:
        issues.append("WARN: No _research_date found at top level.")

    # Collect all field names from the data (excluding internal keys)
    all_data_fields = extract_json_fields(data)

    for field_name in all_data_fields:
        field_meta = meta.get(field_name)
        if not field_meta:
            stats["missing_meta"].append(field_name)
            continue

        # Confidence
        conf = field_meta.get("confidence")
        if conf is None:
            issues.append(f"WARN: {field_name} — missing confidence score")
        elif not isinstance(conf, int) or conf < 1 or conf > 5:
            issues.append(f"ERROR: {field_name} — confidence must be integer 1-5, got {conf}")
        else:
            stats["confidence_scores"].append((field_name, conf))
            if conf <= 2:
                stats["low_confidence"].append((field_name, conf))

        # Sources — required for confidence >= 4, recommended for all
        sources = field_meta.get("sources", [])
        if conf is not None and conf >= 4 and not sources:
            stats["missing_sources_high_conf"].append(field_name)
            issues.append(f"ERROR: {field_name} — confidence {conf} requires source URLs but none provided")

        # Verified date
        if not field_meta.get("verified"):
            stats["missing_verified"].append(field_name)

        # Queries
        if not field_meta.get("queries"):
            stats["missing_queries"].append(field_name)

    if stats["missing_meta"]:
        issues.append(
            f"WARN: {len(stats['missing_meta'])} fields have no _meta entry: "
            f"{', '.join(sorted(stats['missing_meta'])[:10])}"
            + (f" ... and {len(stats['missing_meta']) - 10} more" if len(stats["missing_meta"]) > 10 else "")
        )

    return issues, stats


def validate_json(json_path, all_fields, required_fields, field_categories,
                   category_mapping=None):
    with json_path.open(encoding="utf-8") as f:
        data = json.load(f)

    json_fields = extract_json_fields(data, category_mapping)
    covered = all_fields & json_fields
    missing = all_fields - json_fields
    extra = json_fields - all_fields
    missing_required = missing & required_fields
    missing_by_category = defaultdict(list)
    for field in missing:
        missing_by_category[field_categories.get(field, "Unknown")].append(field)

    # Provenance validation
    prov_issues, prov_stats = validate_provenance(data)

    # Confidence summary
    scores = prov_stats["confidence_scores"]
    avg_confidence = sum(c for _, c in scores) / len(scores) if scores else 0
    confidence_dist = defaultdict(int)
    for _, c in scores:
        confidence_dist[c] += 1

    return {
        "file": json_path.name,
        "total_defined": len(all_fields),
        "covered": len(covered),
        "missing": len(missing),
        "extra": len(extra),
        "coverage_rate": len(covered) / len(all_fields) * 100 if all_fields else 100,
        "missing_required": sorted(missing_required),
        "missing_optional": sorted(missing - required_fields),
        "missing_by_category": {k: sorted(v) for k, v in missing_by_category.items()},
        "extra_fields": sorted(extra),
        "valid_coverage": len(missing_required) == 0,
        # Provenance
        "provenance_issues": prov_issues,
        "has_meta": prov_stats["has_meta"],
        "has_research_date": prov_stats["has_research_date"],
        "meta_coverage": prov_stats["total_meta_fields"],
        "missing_meta_count": len(prov_stats["missing_meta"]),
        "missing_sources_high_conf": prov_stats["missing_sources_high_conf"],
        "avg_confidence": avg_confidence,
        "confidence_dist": dict(confidence_dist),
        "low_confidence_fields": prov_stats["low_confidence"],
        "valid_provenance": (
            prov_stats["has_meta"]
            and len(prov_stats["missing_sources_high_conf"]) == 0
        ),
        # Valid if coverage passes. Provenance is checked separately —
        # old-format JSON (no _meta) passes with a warning, not a failure.
        "valid": (
            len(missing_required) == 0
            and (not prov_stats["has_meta"] or len(prov_stats["missing_sources_high_conf"]) == 0)
        ),
    }


def print_result(result, verbose=True):
    status = "PASS" if result["valid"] else "FAIL"
    line = "=" * 60
    print(f"\n{line}")
    print(f"[{status}] {result['file']}")
    print(line)

    # Coverage
    print(f"Coverage: {result['coverage_rate']:.1f}% ({result['covered']}/{result['total_defined']})")
    if result["missing_required"]:
        print(f"\n[ERROR] Missing required fields ({len(result['missing_required'])}):")
        print("\n".join(f"  - {f}" for f in result["missing_required"]))

    # Provenance
    if result["has_meta"]:
        print(f"\nProvenance: {result['meta_coverage']} fields tracked | "
              f"Avg confidence: {result['avg_confidence']:.1f}/5")
        if result["confidence_dist"]:
            dist_str = " | ".join(f"{k}:{v}" for k, v in sorted(result["confidence_dist"].items()))
            print(f"Confidence distribution: {dist_str}")
        if result["low_confidence_fields"]:
            print(f"\n[INFO] Low confidence fields ({len(result['low_confidence_fields'])}):")
            for fname, conf in sorted(result["low_confidence_fields"]):
                print(f"  - {fname}: {conf}/5")
        if result["missing_sources_high_conf"]:
            print(f"\n[ERROR] High-confidence fields missing source URLs ({len(result['missing_sources_high_conf'])}):")
            for f in result["missing_sources_high_conf"]:
                print(f"  - {f}")
    else:
        print("\n[WARN] No _meta object — provenance tracking missing")

    # Other provenance issues
    if verbose and result["provenance_issues"]:
        other_issues = [i for i in result["provenance_issues"]
                        if not i.startswith("CRITICAL")]
        if other_issues:
            print(f"\n[PROVENANCE] Issues ({len(other_issues)}):")
            for issue in other_issues[:15]:
                print(f"  {issue}")
            if len(other_issues) > 15:
                print(f"  ... and {len(other_issues) - 15} more")

    if verbose and result["missing_optional"]:
        missing_required_set = set(result["missing_required"])
        print(f"\n[WARN] Missing optional fields ({len(result['missing_optional'])}):")
        for cat in sorted(result["missing_by_category"]):
            optional = [f for f in result["missing_by_category"][cat] if f not in missing_required_set]
            if optional:
                print(f"  [{cat}]: {', '.join(optional)}")

    if verbose and result["extra_fields"]:
        extra = result["extra_fields"]
        print(f"\n[INFO] Extra fields ({len(extra)}):")
        print(f"  {', '.join(extra[:10])}")
        if len(extra) > 10:
            print(f"  ... and {len(extra) - 10} more")


def main():
    import argparse
    parser = argparse.ArgumentParser(
        description="Validate research JSON: field coverage, provenance, confidence, sources"
    )
    parser.add_argument("--fields", "-f", type=str, help="Path to fields.yaml", default="fields.yaml")
    parser.add_argument("--json", "-j", type=str, nargs="*", help="JSON file paths to validate")
    parser.add_argument("--dir", "-d", type=str, help="Directory containing JSON files", default="results")
    parser.add_argument("--quiet", "-q", action="store_true", help="Show summary only")
    parser.add_argument("--strict", action="store_true",
                        help="Fail if any field lacks _meta entry or has confidence < 3")
    args = parser.parse_args()

    fields_path = Path(args.fields)
    if not fields_path.exists():
        for p in (Path.cwd() / "fields.yaml", Path.cwd().parent / "fields.yaml"):
            if p.exists():
                fields_path = p
                break
    if not fields_path.exists():
        print(f"[ERROR] fields.yaml not found: {fields_path}")
        sys.exit(1)
    print(f"Field definition file: {fields_path}")

    all_fields, required_fields, field_categories = load_fields_yaml(fields_path)
    category_mapping = build_category_mapping(fields_path)
    print(f"Total fields: {len(all_fields)} (required: {len(required_fields)}, "
          f"optional: {len(all_fields) - len(required_fields)})")

    json_files = (
        [Path(p) for p in args.json]
        if args.json
        else sorted(Path(args.dir).glob("*.json")) if Path(args.dir).exists() else []
    )
    if not json_files:
        print("[WARN] No JSON files found")
        sys.exit(0)

    results = []
    for json_path in json_files:
        if not json_path.exists():
            print(f"[WARN] File not found: {json_path}")
            continue
        result = validate_json(json_path, all_fields, required_fields, field_categories,
                              category_mapping)
        results.append(result)
        print_result(result, verbose=not args.quiet)

    # Summary
    line = "=" * 60
    print(f"\n{line}")
    print("Summary")
    print(line)

    passed = sum(1 for r in results if r["valid"])
    avg_coverage = sum(r["coverage_rate"] for r in results) / len(results) if results else 0
    avg_confidence = sum(r["avg_confidence"] for r in results) / len(results) if results else 0
    meta_count = sum(1 for r in results if r["has_meta"])

    print(f"Validation passed: {passed}/{len(results)}")
    print(f"Average coverage: {avg_coverage:.1f}%")
    print(f"Provenance tracked: {meta_count}/{len(results)} files")
    print(f"Average confidence: {avg_confidence:.1f}/5")

    # Aggregate low-confidence fields across all items
    low_conf_counts = defaultdict(int)
    for r in results:
        for fname, _ in r.get("low_confidence_fields", []):
            low_conf_counts[fname] += 1
    if low_conf_counts:
        print(f"\nFrequently low-confidence fields (confidence <= 2):")
        for fname, count in sorted(low_conf_counts.items(), key=lambda x: -x[1])[:10]:
            print(f"  {fname}: low in {count}/{len(results)} items")

    if args.strict:
        strict_fail = any(
            not r.get("has_meta", False) or
            r.get("missing_meta_count", 0) > 0 or
            any(c < 3 for _, c in r.get("low_confidence_fields", []))
            for r in results
        )
        if strict_fail:
            print("\n[STRICT] Strict mode: failing due to missing _meta or confidence < 3")
            sys.exit(1)

    if passed < len(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
