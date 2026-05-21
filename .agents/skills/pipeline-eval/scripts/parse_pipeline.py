#!/usr/bin/env python3
"""Parse a pipeline.json (n8n / orchestrator format) into a manifest of stages.

Output: <out_dir>/manifest.json — list of stages with metadata.
Used as the entry point for all 8 modes.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path


def parse_pipeline(pipeline_path: Path) -> list[dict]:
    """Walk pipeline.json and extract every stage prompt + metadata."""
    with open(pipeline_path) as f:
        data = json.load(f)

    stages = []
    idx = 0
    for group, items in data.items():
        if not isinstance(items, list) or not items:
            continue
        if not isinstance(items[0], dict):
            continue
        for p in items:
            idx += 1
            name = p.get("name", "unnamed")
            content = p.get("content", "")
            slug = re.sub(r"[^a-z0-9_]+", "_", name.lower()).strip("_")
            stage_id = f"{idx:02d}_{group}__{slug}"
            stages.append({
                "stage_id": stage_id,
                "idx": idx,
                "group": group,
                "name": name,
                "content": content,
                "content_md5": hashlib.md5(content.encode()).hexdigest(),
                "length_chars": len(content),
                "webSearch": p.get("webSearch", False),
                "jsonOutput": p.get("jsonOutput", False),
            })
    return stages


def extract_placeholders(prompt: str) -> list[str]:
    """Extract {placeholder}, [insert X], <X> etc. from prompt text."""
    patterns = [
        r"\{\{?\s*(\w+)\s*\}?\}",
        r"\[вставьте\s+([^\]]+)\]",
        r"\[insert\s+([^\]]+)\]",
        r"\{\$(\w+)\}",
    ]
    found = []
    for pat in patterns:
        for m in re.finditer(pat, prompt, re.IGNORECASE):
            found.append(m.group(1).strip())
    return sorted(set(found))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipeline", required=True, help="Path to pipeline.json")
    ap.add_argument("--out", required=True, help="Output directory")
    args = ap.parse_args()

    pipeline_path = Path(args.pipeline)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    stages = parse_pipeline(pipeline_path)

    # Extract placeholders per stage
    for s in stages:
        s["placeholders"] = extract_placeholders(s["content"])

    # Detect exact-duplicate bodies
    by_md5 = {}
    for s in stages:
        by_md5.setdefault(s["content_md5"], []).append(s["stage_id"])
    duplicates = [v for v in by_md5.values() if len(v) > 1]

    manifest = {
        "pipeline_path": str(pipeline_path),
        "total_stages": len(stages),
        "stages": stages,
        "exact_duplicates": duplicates,
    }
    with open(out_dir / "manifest.json", "w") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    # Also extract individual prompt files for downstream modes
    prompts_dir = out_dir / "prompts"
    prompts_dir.mkdir(exist_ok=True)
    for s in stages:
        with open(prompts_dir / f"{s['stage_id']}.md", "w") as f:
            f.write(f"# {s['stage_id']}\n\ngroup: {s['group']}\nname: {s['name']}\n"
                    f"webSearch: {s['webSearch']}\njsonOutput: {s['jsonOutput']}\n\n---\n\n")
            f.write(s["content"])

    print(f"Parsed {len(stages)} stages → {out_dir / 'manifest.json'}")
    print(f"Exact-duplicate body groups: {len(duplicates)}")
    if duplicates:
        for g in duplicates:
            print(f"  {g}")


if __name__ == "__main__":
    main()
