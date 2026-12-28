#!/usr/bin/env python3
"""Model-agnostic, offline 4-way benchmark framework (standard library only).

Compares Human Touch, Zero Slop, Humanizer and No AI Slop from imported outputs using the
same model, source cases, instructions, fresh isolated sessions and pinned versions.

Usage:
    python3 evals/benchmark_4way.py validate <run_dir>
    python3 evals/benchmark_4way.py make-judge <run_dir> [--swap] [--seed 42]
    python3 evals/benchmark_4way.py score <run_dir> [--json] [--out report.md]

Never overwrites evals/results/benchmark.md, evals/runs.csv or baseline_v2.4.0.json.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import random
import re
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "skills" / "human-touch" / "scripts"))

from judge import PROMPT  # noqa: E402
from score import score_case  # noqa: E402

SKILLS = ("human-touch", "zero-slop", "humanizer", "no-ai-slop")
REQUIRED_META = ("run_id", "data_origin", "model", "model_version", "date", "session_isolation", "instruction_template", "skills")
PROTECTED_FILES = {
    (HERE / "results" / "benchmark.md").resolve(),
    (HERE / "runs.csv").resolve(),
    (HERE / "results" / "baseline_v2.4.0.json").resolve(),
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _safe_child(base: Path, *parts: str) -> Path:
    """Resolve a path strictly inside `base`; rejects traversal and escaping symlinks."""
    base_res = base.resolve()
    for part in parts:
        p = Path(part)
        if p.is_absolute() or ".." in p.parts:
            raise ValueError(f"unsafe path segment: {part!r}")
    target = (base_res.joinpath(*parts)).resolve()
    if target != base_res and base_res not in target.parents:
        raise ValueError(f"path escapes base directory: {target}")
    return target


def _load_cases(evals_json: Path | None = None) -> dict[str, dict]:
    meta = json.loads((evals_json or HERE / "evals.json").read_text(encoding="utf8"))
    return {c["id"]: c for c in meta["cases"]}


def _source_hashes(cases: dict[str, dict]) -> dict[str, str]:
    out = {}
    for cid, c in sorted(cases.items()):
        p = _safe_child(HERE, c["file"])
        out[cid] = sha256_file(p)
    return out


def validate_run(run_dir: Path, evals_json: Path | None = None) -> dict:
    """Validate run.json, paths, source hashes and output completeness. Never raises on bad JSON."""
    errors: list[str] = []
    warnings: list[str] = []
    run_dir = run_dir.resolve()
    manifest_path = run_dir / "run.json"
    if not manifest_path.is_file():
        return {"ok": False, "errors": [f"missing run.json in {run_dir}"], "warnings": [], "manifest": None,
                "present": {}, "missing": {}, "incomplete_cases": []}
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf8"))
    except (OSError, json.JSONDecodeError) as e:
        return {"ok": False, "errors": [f"invalid run.json: {e}"], "warnings": [], "manifest": None,
                "present": {}, "missing": {}, "incomplete_cases": []}
    if not isinstance(manifest, dict):
        return {"ok": False, "errors": ["run.json must be a JSON object"], "warnings": [], "manifest": None,
                "present": {}, "missing": {}, "incomplete_cases": []}

    for field in REQUIRED_META:
        if not manifest.get(field):
            errors.append(f"missing required field in run.json: {field}")
    if manifest.get("data_origin") not in ("mock", "real"):
        errors.append(f"data_origin must be 'mock' or 'real', got {manifest.get('data_origin')!r}")

    skills_meta = manifest.get("skills")
    if not isinstance(skills_meta, dict) or not skills_meta:
        errors.append("skills must be a non-empty object mapping skill name to version metadata")
        skills_meta = {}
    else:
        for s, info in skills_meta.items():
            if s not in SKILLS:
                errors.append(f"unknown skill {s!r}; expected one of {SKILLS}")
            if not isinstance(info, dict) or not info.get("version"):
                errors.append(f"skill {s!r} must include a non-empty 'version'")
            elif "unpinned" in str(info.get("version")).lower():
                warnings.append(f"skill {s!r} version is unpinned: {info.get('version')!r}")

    cases = _load_cases(evals_json)
    actual_hashes = _source_hashes(cases)
    declared_hashes = manifest.get("source_hashes")
    if isinstance(declared_hashes, dict):
        for cid, h in declared_hashes.items():
            if cid in actual_hashes and actual_hashes[cid] != h:
                errors.append(f"source hash mismatch for case {cid!r}")

    present: dict[str, list[str]] = {}
    missing: dict[str, list[str]] = {}
    outputs_root = run_dir / "outputs"
    for s in skills_meta:
        if s not in SKILLS:
            continue
        present[s], missing[s] = [], []
        try:
            s_dir = _safe_child(outputs_root, s)
        except ValueError as e:
            errors.append(str(e))
            continue
        for cid in sorted(cases):
            try:
                f = _safe_child(s_dir, f"{cid}.txt")
            except ValueError as e:
                errors.append(str(e))
                continue
            if f.is_file() and f.read_text(encoding="utf8", errors="replace").strip():
                present[s].append(cid)
            else:
                missing[s].append(cid)
        if missing[s]:
            warnings.append(f"skill {s!r} missing {len(missing[s])}/{len(cases)} case output(s)")
    missing_skills = [s for s in SKILLS if s not in skills_meta]
    if missing_skills:
        warnings.append(f"manifest omits skill(s): {', '.join(missing_skills)}")

    incomplete = sorted(cid for cid in cases if any(cid not in present.get(s, []) for s in present))
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "manifest": manifest,
        "source_hashes": actual_hashes,
        "present": present,
        "missing": missing,
        "incomplete_cases": incomplete,
        "total_cases": len(cases),
    }


def make_judge(run_dir: Path, swap: bool = True, seed: int = 42, evals_json: Path | None = None) -> dict:
    """Create blind round-robin pairwise prompts with opaque filenames and a separated key."""
    v = validate_run(run_dir, evals_json)
    if not v["ok"]:
        raise ValueError("cannot build judge prompts: " + "; ".join(v["errors"]))
    cases = _load_cases(evals_json)
    rng = random.Random(seed)
    run_dir = run_dir.resolve()
    prompts_dir = run_dir / "judge" / "prompts"
    private_dir = run_dir / "judge" / "private"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    private_dir.mkdir(parents=True, exist_ok=True)

    active_skills = [s for s in SKILLS if s in v["present"]]
    _clear_generated_prompts(prompts_dir, private_dir / "key.csv")
    rows = []
    pair_num = 0
    for cid in sorted(cases):
        avail = [s for s in active_skills if cid in v["present"][s]]
        if len(avail) < 2:
            continue
        source = _safe_child(HERE, cases[cid]["file"]).read_text(encoding="utf8")
        for s1, s2 in itertools.combinations(avail, 2):
            pair_num += 1
            pair_id = f"pair_{pair_num:04d}"
            t1 = _safe_child(run_dir, "outputs", s1, f"{cid}.txt").read_text(encoding="utf8")
            t2 = _safe_child(run_dir, "outputs", s2, f"{cid}.txt").read_text(encoding="utf8")
            first_is_s1 = rng.random() < 0.5
            orders = [first_is_s1, not first_is_s1] if swap else [first_is_s1]
            for i, is_s1_first in enumerate(orders):
                fname = f"{pair_id}{'_swap' if i else ''}.md"
                a_txt, b_txt = (t1, t2) if is_s1_first else (t2, t1)
                a_skill, b_skill = (s1, s2) if is_s1_first else (s2, s1)
                (prompts_dir / fname).write_text(
                    PROMPT.format(source=source.strip(), a=a_txt.strip(), b=b_txt.strip()),
                    encoding="utf8",
                )
                rows.append({"file": fname, "pair_id": pair_id, "case": cid, "cohort": _cohort(cases[cid]["type"]),
                             "A": a_skill, "B": b_skill, "is_swap": "1" if i else "0"})

    with open(private_dir / "key.csv", "w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "pair_id", "case", "cohort", "A", "B", "is_swap"])
        w.writeheader()
        w.writerows(rows)

    cfg = {
        "seed": seed,
        "swap": swap,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "pairs": pair_num,
        "prompt_files": len(rows),
        "incomplete_cases": v["incomplete_cases"],
        "source_hashes": v["source_hashes"],
    }
    (private_dir / "judge_config.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf8")

    ai_csv = run_dir / "judge" / "ai_answers.csv"
    if not ai_csv.exists():
        ai_csv.write_text("file,evaluator_id,evaluator_model,verdict\n", encoding="utf8")
    human_csv = run_dir / "judge" / "human_answers.csv"
    if not human_csv.exists():
        human_csv.write_text("file,evaluator_id,verdict\n", encoding="utf8")
    return cfg


def _clear_generated_prompts(prompts_dir: Path, prev_key_path: Path) -> None:
    """Remove only regular non-symlink prompt files previously generated by make_judge()."""
    prev_files: set[str] = set()
    if prev_key_path.is_file():
        try:
            with open(prev_key_path, encoding="utf8", newline="") as fh:
                prev_files = {(r.get("file") or "").strip() for r in csv.DictReader(fh)}
        except (OSError, csv.Error):
            prev_files = set()
    gen_rx = re.compile(r"^pair_\d{4}(?:_swap)?\.md$")
    for p in list(prompts_dir.iterdir()):
        if p.is_symlink() or not p.is_file():
            continue
        if not gen_rx.match(p.name):
            continue
        if p.name in prev_files:
            p.unlink()
            continue
        try:
            head = p.read_text(encoding="utf8", errors="replace")[:80]
        except OSError:
            continue
        if head.startswith("You are judging two edits of the same text."):
            p.unlink()


def _cohort(case_type: str) -> str:
    return "clean-control" if case_type == "clean-control" else "problematic"


def _read_swap_status(key_path: Path) -> str:
    cfg_path = key_path.parent / "judge_config.json"
    if not cfg_path.is_file():
        return "unknown"
    try:
        cfg = json.loads(cfg_path.read_text(encoding="utf8"))
    except (OSError, json.JSONDecodeError):
        return "unknown"
    if not isinstance(cfg, dict) or not isinstance(cfg.get("swap"), bool):
        return "unknown"
    return "enabled" if cfg["swap"] else "disabled"


def _resolve_answers(answers_path: Path, key_path: Path) -> dict:
    """Decode blind answers into win/loss/tie rates per skill & cohort, guarding swap flips & duplicates."""
    swap_status = _read_swap_status(key_path)
    empty = {"present": False, "judgements": 0, "malformed_rows": 0, "duplicate_rows": 0,
             "invalid_conflicts": 0, "position_flips": 0, "swap_status": swap_status,
             "incomplete_swap_pairs": 0, "by_cohort": {}}
    if not answers_path.is_file() or not key_path.is_file():
        return empty
    try:
        with open(key_path, encoding="utf8", newline="") as fh:
            key = {r["file"]: r for r in csv.DictReader(fh)}
        with open(answers_path, encoding="utf8", newline="") as fh:
            raw_rows = list(csv.DictReader(fh))
    except (OSError, csv.Error, KeyError):
        return {**empty, "present": True, "malformed_rows": 1}

    # First pass: deduplicate identical (evaluator_id, file) rows; invalidate conflicting duplicates.
    by_ef: dict[tuple[str, str], list[tuple[dict, str]]] = defaultdict(list)
    malformed = 0
    for row in raw_rows:
        fname = (row.get("file") or "").strip()
        verdict = (row.get("verdict") or "").strip().upper()
        ev = (row.get("evaluator_id") or "default").strip() or "default"
        k = key.get(fname)
        if not k or verdict not in ("A", "B", "TIE"):
            malformed += 1
            continue
        winner = "tie" if verdict == "TIE" else k[verdict]
        by_ef[(ev, fname)].append((k, winner))

    grouped: dict[tuple[str, str], list[tuple[dict, str]]] = defaultdict(list)
    conflicted_pairs: set[tuple[str, str]] = set()
    duplicates = 0
    for (ev, fname), entries in by_ef.items():
        k0 = entries[0][0]
        winners = {w for _, w in entries}
        if len(winners) > 1:
            conflicted_pairs.add((ev, k0["pair_id"]))
            continue
        duplicates += len(entries) - 1
        grouped[(ev, k0["pair_id"])].append(entries[0])

    invalid_conflicts = len(conflicted_pairs)
    for cp in conflicted_pairs:
        grouped.pop(cp, None)

    stats: dict[str, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(lambda: {"wins": 0, "losses": 0, "ties": 0, "n": 0}))
    flips = 0
    incomplete_swaps = 0
    resolved = 0
    for (_, _), entries in grouped.items():
        k0 = entries[0][0]
        if swap_status == "enabled" and len(entries) < 2:
            incomplete_swaps += 1
        winners = {w for _, w in entries}
        if len(entries) >= 2 and len(winners) > 1:
            final = "tie"
            flips += 1
        else:
            final = entries[0][1]
        resolved += 1
        for cohort in ("all", k0["cohort"]):
            for s in (k0["A"], k0["B"]):
                st = stats[cohort][s]
                st["n"] += 1
                if final == "tie":
                    st["ties"] += 1
                elif final == s:
                    st["wins"] += 1
                else:
                    st["losses"] += 1

    by_cohort = {}
    for cohort, skill_map in stats.items():
        by_cohort[cohort] = {
            s: {**st,
                "win_rate": round(st["wins"] / st["n"], 3) if st["n"] else 0.0,
                "loss_rate": round(st["losses"] / st["n"], 3) if st["n"] else 0.0,
                "tie_rate": round(st["ties"] / st["n"], 3) if st["n"] else 0.0}
            for s, st in sorted(skill_map.items())
        }
    return {"present": True, "judgements": resolved, "malformed_rows": malformed,
            "duplicate_rows": duplicates, "invalid_conflicts": invalid_conflicts,
            "position_flips": flips, "swap_status": swap_status,
            "incomplete_swap_pairs": incomplete_swaps, "by_cohort": by_cohort}


def _mean(vals) -> float:
    vs = list(vals)
    return statistics.mean(vs) if vs else 0.0


def score_run(run_dir: Path, evals_json: Path | None = None) -> dict:
    v = validate_run(run_dir, evals_json)
    if not v["ok"]:
        raise ValueError("invalid run: " + "; ".join(v["errors"]))
    cases = _load_cases(evals_json)
    run_dir = run_dir.resolve()

    automated: dict[str, dict[str, dict]] = {}
    critical_failures: list[dict] = []
    for s, cids in v["present"].items():
        automated[s] = {}
        for cid in cids:
            orig = _safe_child(HERE, cases[cid]["file"]).read_text(encoding="utf8")
            rev = _safe_child(run_dir, "outputs", s, f"{cid}.txt").read_text(encoding="utf8")
            sc = score_case(orig, rev)
            sc["cohort"] = _cohort(cases[cid]["type"])
            automated[s][cid] = sc
            reasons = []
            if sc["numbers_lost"]:
                reasons.append(f"lost numbers: {', '.join(sc['numbers_lost'])}")
            if sc["citations_added"]:
                reasons.append(f"added citations: {', '.join(sc['citations_added'])}")
            if sc["citations_kept"] < 1.0:
                reasons.append("dropped citation")
            if sc["notes_inserted"]:
                reasons.append(f"{sc['notes_inserted']} note(s) inserted")
            if sc["format_damage"]:
                reasons.append("format/LaTeX damaged")
            if sc["high_flags"]:
                reasons.append(f"{sc['high_flags']} high meaning flag(s)")
            if reasons:
                critical_failures.append({"skill": s, "case": cid, "cohort": sc["cohort"], "reasons": reasons})

    counts = {s: len(rows) for s, rows in automated.items()}
    pop_mismatch = len(set(counts.values())) > 1 if counts else False
    key_path = run_dir / "judge" / "private" / "key.csv"
    ai_judge = _resolve_answers(run_dir / "judge" / "ai_answers.csv", key_path)
    human_judge = _resolve_answers(run_dir / "judge" / "human_answers.csv", key_path)

    return {
        "manifest": v["manifest"],
        "source_hashes": v["source_hashes"],
        "warnings": v["warnings"],
        "incomplete_cases": v["incomplete_cases"],
        "missing": v["missing"],
        "sample_population_mismatch": pop_mismatch,
        "automated": automated,
        "critical_failures": critical_failures,
        "ai_judge": ai_judge,
        "human_judge": human_judge,
    }


def _judge_md(title: str, j: dict) -> list[str]:
    lines = [f"## {title}", ""]
    if not j["present"] or j["judgements"] == 0:
        lines += ["_No verdicts recorded yet._", ""]
        return lines
    lines.append(
        f"Resolved pairs: **{j['judgements']}** · Position-bias flips (counted as tie): **{j['position_flips']}** · "
        f"Swap status: **{j['swap_status']}** · Incomplete swap pairs: **{j['incomplete_swap_pairs']}** · "
        f"Duplicates deduplicated: **{j['duplicate_rows']}** · Conflicting duplicates invalidated: **{j['invalid_conflicts']}** · "
        f"Malformed rows ignored: **{j['malformed_rows']}**"
    )
    if j["swap_status"] == "unknown":
        lines.append("_Swap configuration missing (`judge_config.json`): swap completeness cannot be verified._")
    if j["judgements"] < 30:
        lines.append("_Small sample (n < 30): do not declare an overall winner from these results._")
    lines.append("")
    for cohort in ("problematic", "clean-control", "all"):
        cmap = j["by_cohort"].get(cohort)
        if not cmap:
            continue
        lines += [f"### Cohort: {cohort}", "", "| Skill | n | Win rate | Loss rate | Tie rate |", "|---|---|---|---|---|"]
        for s, st in cmap.items():
            lines.append(f"| {s} | {st['n']} | {st['win_rate']:.1%} | {st['loss_rate']:.1%} | {st['tie_rate']:.1%} |")
        lines.append("")
    return lines


def to_markdown(r: dict) -> str:
    m = r["manifest"]
    lines = [f"# 4-Way Benchmark Report: {m['run_id']}", ""]
    if m["data_origin"] == "mock":
        lines += ["> **MOCK VALIDATION — NOT REAL BENCHMARK RESULTS.** Generated from synthetic test outputs only.", ""]
    lines += [
        f"- **Data origin:** `{m['data_origin']}`",
        f"- **Model:** `{m['model']}` (version: `{m['model_version']}`)",
        f"- **Date:** `{m['date']}` · **Session isolation:** `{m['session_isolation']}`",
        f"- **Skills:** " + ", ".join(f"`{s}` v`{i['version']}`" for s, i in m["skills"].items()),
        "",
    ]
    if r["sample_population_mismatch"] or r["incomplete_cases"]:
        lines += ["> **Incomplete outputs:** " + (f"{len(r['incomplete_cases'])} case(s) missing at least one skill: {', '.join(r['incomplete_cases'][:10])}." if r["incomplete_cases"] else "")
                  + (" Sample populations differ across skills — do not compare aggregate means directly." if r["sample_population_mismatch"] else ""), ""]

    lines += [
        "## 1. Automated checks (preservation-first)", "",
        "| Skill | Cohort | n | High flags | Claim flags | Numbers kept | Citations kept | Citations added | Hedges lost | Boosters added | Notes in text | Format damage | Edit ratio | Patterns before → after | Readability Δ |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for s, rows in r["automated"].items():
        for cohort in ("problematic", "clean-control"):
            sub = [v for v in rows.values() if v["cohort"] == cohort]
            if not sub:
                continue
            lines.append(
                f"| {s} | {cohort} | {len(sub)} | {sum(v['high_flags'] for v in sub)} | {sum(v['claim_flags'] for v in sub)} | "
                f"{_mean(v['numbers_kept'] for v in sub):.0%} | {_mean(v['citations_kept'] for v in sub):.0%} | "
                f"{sum(len(v['citations_added']) for v in sub)} | {sum(v['hedges_lost'] for v in sub)} | "
                f"{sum(v['boosters_added'] for v in sub)} | {sum(v['notes_inserted'] for v in sub)} | "
                f"{sum(v['format_damage'] for v in sub)} | {_mean(v['edit_ratio'] for v in sub):.0%} | "
                f"{sum(v['patterns_before'] for v in sub)} → {sum(v['patterns_after'] for v in sub)} | "
                f"{_mean(v['readability_delta'] for v in sub):+.1f} |"
            )
    lines.append("")
    if r["critical_failures"]:
        lines += ["### Critical preservation failures (never offset by readability or pattern reduction)", ""]
        for cf in r["critical_failures"]:
            lines.append(f"- `{cf['skill']}` / `{cf['case']}` ({cf['cohort']}): {'; '.join(cf['reasons'])}")
        lines.append("")
    lines += _judge_md("2. AI judge verdicts (kept separate from human preference)", r["ai_judge"])
    lines += _judge_md("3. Human preference verdicts (kept separate from AI judge)", r["human_judge"])
    lines += [
        "## Limitations", "",
        "- Automated checks detect common meaning/format risks; they cannot prove meaning or voice is preserved.",
        "- Voice metrics are diagnostic only, not definitive proof of voice retention.",
        "- Small samples must not be presented as proof of universal superiority or detector bypass.",
        "",
    ]
    return "\n".join(lines)


def _check_not_protected(out_path: Path) -> None:
    if out_path.resolve() in PROTECTED_FILES:
        raise ValueError(f"refusing to overwrite protected benchmark file: {out_path}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="benchmark_4way.py", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_val = sub.add_parser("validate")
    p_val.add_argument("run_dir", type=Path)
    p_mj = sub.add_parser("make-judge")
    p_mj.add_argument("run_dir", type=Path)
    p_mj.add_argument("--swap", action="store_true", default=True)
    p_mj.add_argument("--no-swap", dest="swap", action="store_false")
    p_mj.add_argument("--seed", type=int, default=42)
    p_sc = sub.add_parser("score")
    p_sc.add_argument("run_dir", type=Path)
    p_sc.add_argument("--json", action="store_true")
    p_sc.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "validate":
            res = validate_run(a.run_dir)
            print(json.dumps({k: v for k, v in res.items() if k != "source_hashes"}, indent=2))
            return 0 if res["ok"] else 1
        if a.cmd == "make-judge":
            cfg = make_judge(a.run_dir, swap=a.swap, seed=a.seed)
            print(f"wrote {cfg['prompt_files']} blind prompt(s) ({cfg['pairs']} pair(s), seed={cfg['seed']})")
            return 0
        if a.cmd == "score":
            res = score_run(a.run_dir)
            if a.json:
                print(json.dumps(res, indent=2))
                return 0
            md = to_markdown(res)
            if a.out:
                _check_not_protected(a.out)
                a.out.parent.mkdir(parents=True, exist_ok=True)
                a.out.write_text(md, encoding="utf8")
            print(md)
            return 0
    except (ValueError, OSError) as e:
        print(f"benchmark_4way: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
