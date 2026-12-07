"""Executable workflow blueprint runner and 3-tier verification engine for b graph."""

import datetime
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
BLUEPRINTS_DIR = HERE.parent / "blueprints"
SKILLS_DIR = HERE.parents[2]
ROOT_CAUSE_BUCKETS = {
    "none",
    "instructions",
    "model_behaviour",
    "input_properties",
    "missing_information",
    "step_handoffs",
}


def _yaml():
    try:
        import yaml
    except ImportError:                                  # pragma: no cover
        sys.exit("b graph workflow needs PyYAML. Run python3 -m pip install --user pyyaml and retry.")
    return yaml


def list_blueprints(extra_dir=None):
    ym = _yaml()
    roots = [BLUEPRINTS_DIR]
    if extra_dir:
        roots.append(pathlib.Path(extra_dir).expanduser().resolve())
    items = []
    seen = set()
    for root in roots:
        if not root.is_dir():
            continue
        for bp_file in sorted(root.glob("*/blueprint.yaml")):
            name = bp_file.parent.name
            if name in seen:
                continue
            seen.add(name)
            data = ym.safe_load(bp_file.read_text(encoding="utf-8")) or {}
            wf = data.get("workflow", {}) or {}
            meta = data.get("meta", {}) or {}
            items.append({
                "name": name,
                "title": str(wf.get("title") or meta.get("title") or name),
                "version": str(wf.get("version", "1.0.0")),
                "description": str(wf.get("description") or meta.get("lede") or ""),
                "path": str(bp_file),
            })
    return items


def _substitute(obj, mapping):
    if isinstance(obj, str):
        out = obj
        for k, v in mapping.items():
            out = out.replace("{" + k + "}", str(v))
        return out
    if isinstance(obj, list):
        return [_substitute(item, mapping) for item in obj]
    if isinstance(obj, dict):
        return {k: _substitute(v, mapping) for k, v in obj.items()}
    return obj


def _find_blueprint(name, extra_dir=None):
    candidates = []
    if extra_dir:
        candidates.append(pathlib.Path(extra_dir).expanduser().resolve() / name / "blueprint.yaml")
    candidates.append(BLUEPRINTS_DIR / name / "blueprint.yaml")
    direct = pathlib.Path(name).expanduser()
    if direct.is_file():
        candidates.insert(0, direct)
    for cand in candidates:
        if cand.is_file():
            return cand.resolve()
    raise SystemExit(
        f"b graph workflow init: blueprint {name!r} not found. Run b graph workflow list to see available blueprints."
    )


def _runtime_mapping(st, state_path):
    wf = st.get("workflow", {}) or {}
    bp_name = str(wf.get("blueprint", ""))
    bp_dir = BLUEPRINTS_DIR / bp_name if bp_name else BLUEPRINTS_DIR
    vault_raw = str(wf.get("vault", "") or "")
    return {
        "blueprint_dir": str(bp_dir),
        "skills_dir": str(SKILLS_DIR),
        "run_dir": str(state_path.parent),
        "input_rel": str(wf.get("input_rel", "")),
        "variant": str(wf.get("variant", "standard")),
        "vault": vault_raw,
        "python": sys.executable,
    }


def _resolve_vault_path(vault):
    raw = str(vault or "").strip()
    if not raw:
        return ""
    candidate = pathlib.Path(raw).expanduser()
    if candidate.is_dir() or "/" in raw or raw.startswith("~") or raw.startswith("."):
        return str(candidate.resolve())
    vaults_env = os.environ.get("VAULTS_ROOT")
    base = pathlib.Path(vaults_env).expanduser() if vaults_env else (pathlib.Path.home() / "vaults")
    vault_candidate = base / raw
    if vault_candidate.is_dir():
        return str(vault_candidate.resolve())
    return str(candidate.resolve())


def _truncate_note(text, limit=92):
    clean = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(clean) <= limit:
        return clean
    return clean[: limit - 3].rstrip(" ,;:-") + "..."


def init_workflow(
    blueprint_name,
    run_dir,
    input_path,
    title=None,
    variant="standard",
    vault="",
    meeting_date=None,
    actor="agent",
    blueprints_dir=None,
    render_fn=None,
):
    ym = _yaml()
    bp_file = _find_blueprint(blueprint_name, blueprints_dir)
    run_path = pathlib.Path(run_dir).expanduser().resolve()
    run_path.mkdir(parents=True, exist_ok=True)
    input_rel = ""
    if input_path:
        src = pathlib.Path(input_path).expanduser().resolve()
        if not src.is_file():
            raise SystemExit(f"b graph workflow init: input file not found: {src}.")
        in_dir = run_path / "input"
        in_dir.mkdir(parents=True, exist_ok=True)
        dst = in_dir / src.name
        if src != dst:
            shutil.copy2(src, dst)
        input_rel = f"input/{src.name}"

    today = datetime.date.today().isoformat()
    raw = ym.safe_load(bp_file.read_text(encoding="utf-8")) or {}
    wf = raw.get("workflow", {}) or {}
    raw_title = (title or "").strip()
    inferred_date = (meeting_date or "").strip()
    title_date_match = re.match(r"^(\d{4}-\d{2}-\d{2})\s+(.+)$", raw_title)
    if title_date_match:
        if not inferred_date:
            inferred_date = title_date_match.group(1)
        raw_title = title_date_match.group(2).strip()
    effective_date = inferred_date or today
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", effective_date):
        raise SystemExit(f"b graph workflow init: --date must be YYYY-MM-DD (got {effective_date!r}).")
    run_title = raw_title or f"{wf.get('title', bp_file.parent.name)} ({effective_date})"
    clean_title = re.sub(r"[^A-Za-z0-9 -]+", "", run_title).strip() or "Meeting Minutes"
    clean_title = re.sub(r"\s+", " ", clean_title)
    minutes_file = f"{effective_date} {clean_title}.md"
    pdf_file = f"{effective_date} {clean_title} Minutes.pdf"
    html_minutes_file = f"{effective_date} {clean_title} Minutes.html"
    init_mapping = {
        "input_rel": input_rel,
        "title": run_title,
        "variant": variant or "standard",
        "date": effective_date,
        "minutes_file": minutes_file,
        "pdf_file": pdf_file,
        "html_minutes_file": html_minutes_file,
    }
    state = _substitute(raw, init_mapping)
    state.setdefault("meta", {})["title"] = run_title
    state["meta"]["updated"] = today
    state.setdefault("workflow", {})["blueprint"] = bp_file.parent.name
    state["workflow"]["input_rel"] = input_rel
    state["workflow"]["variant"] = variant or "standard"
    state["workflow"]["date"] = effective_date
    state["workflow"]["minutes_file"] = minutes_file
    state["workflow"]["pdf_file"] = pdf_file
    if vault:
        state["workflow"]["vault"] = _resolve_vault_path(vault)

    state_file = run_path / "run.state.yaml"
    state_file.write_text(
        ym.safe_dump(state, sort_keys=False, allow_unicode=True, width=120),
        encoding="utf-8",
    )
    html_file = run_path / "run.html"
    if render_fn is not None:
        rc = render_fn([str(state_file), "--actor", actor])
        if rc != 0:
            raise SystemExit(f"b graph workflow init: initial render failed with exit {rc}.")
    return {
        "blueprint": bp_file.parent.name,
        "run_dir": str(run_path),
        "state_file": str(state_file),
        "html_file": str(html_file),
        "input_rel": input_rel,
        "minutes_file": minutes_file,
        "pdf_file": pdf_file,
    }


def _parse_cmd_checks(kind, tier, cmd, proc):
    stdout = (proc.stdout or "").strip()
    stderr = (proc.stderr or "").strip()
    if stdout:
        try:
            parsed = json.loads(stdout)
            if isinstance(parsed, dict) and isinstance(parsed.get("checks"), list):
                ok = bool(parsed.get("ok", proc.returncode == 0))
                return ok, parsed["checks"], parsed.get("findings") or []
        except json.JSONDecodeError:
            pass
    ok = proc.returncode == 0
    detail = (stdout or stderr or f"exit {proc.returncode}")[:240]
    label = tier or ("1 · Script" if kind == "script" else "2 · Reference")
    return ok, [{"tier": label, "state": "pass" if ok else "fail", "desc": detail}], ([] if ok else [detail])


def verify_node(state_path, node_id, mutate_fn, find_node_fn, actor="agent", dry_run=False):
    ym = _yaml()
    sp = pathlib.Path(state_path).expanduser().resolve()
    if not sp.is_file():
        raise SystemExit(f"b graph workflow verify: state file not found: {sp}.")
    st_preview = ym.safe_load(sp.read_text(encoding="utf-8")) or {}
    nd_preview = find_node_fn(st_preview, node_id)
    if nd_preview is None:
        raise SystemExit(f"b graph workflow verify: node {node_id!r} not found.")
    checks_spec = nd_preview.get("verify") or []
    runnable = [c for c in checks_spec if isinstance(c, dict) and c.get("kind", "script") in ("script", "reference") and c.get("cmd")]
    if not runnable:
        raise SystemExit(f"b graph workflow verify: node {node_id!r} has no runnable script/reference verify commands.")

    rt_map = _runtime_mapping(st_preview, sp)
    all_ok = True
    results = []
    findings = []
    for item in runnable:
        cmd = _substitute(str(item["cmd"]), rt_map)
        kind = str(item.get("kind", "script"))
        tier = str(item.get("tier", ""))
        if dry_run:
            results.append({"tier": tier or kind, "state": "wait", "desc": f"[dry-run] {cmd}"})
            continue
        argv = shlex.split(cmd)
        proc = subprocess.run(argv, cwd=str(sp.parent), capture_output=True, text=True)
        ok, parsed_checks, parsed_findings = _parse_cmd_checks(kind, tier, cmd, proc)
        results.extend(parsed_checks)
        findings.extend(parsed_findings)
        if not ok:
            all_ok = False

    if dry_run:
        return {"node": node_id, "dry_run": True, "ok": True, "checks": results}

    def _apply(st):
        nd = find_node_fn(st, node_id)
        prev = str(nd.get("status", "ready"))
        ts = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
        retries = int(nd.get("retries", 0) or 0)
        max_retries = int(nd.get("max_retries", 2) or 2)
        nd["verify_results"] = results
        nd.pop("lease", None)
        if all_ok:
            nd["status"] = "done"
            outcome = "pass"
            note = f"verified ({len(results)} checks passed)"
        elif retries + 1 < max_retries:
            nd["retries"] = retries + 1
            nd["status"] = "fail"
            outcome = "retry"
            first_err = str(findings[0])[:160] if findings else "verification check failed"
            note = f"retry {retries + 1}/{max_retries}: {first_err}"
            nd["note"] = note
        else:
            nd["retries"] = retries + 1
            nd["status"] = "gate"
            outcome = "escalate"
            first_err = str(findings[0])[:160] if findings else "verification retries exhausted"
            note = f"escalated to human gate ({retries + 1}/{max_retries}): {first_err}"
            nd["note"] = note
        ev = {
            "ts": ts,
            "node": node_id,
            "from": prev,
            "to": nd["status"],
            "actor": actor,
            "note": note,
            "outcome": outcome,
        }
        return {
            "node": node_id,
            "from": prev,
            "to": nd["status"],
            "outcome": outcome,
            "ok": all_ok,
            "retries": int(nd.get("retries", 0) or 0),
            "max_retries": max_retries,
            "checks": results,
            "findings": findings,
        }, ev

    return mutate_fn(sp, _apply, actor=actor, dry_run=False)


def build_judge_packet(state_path, node_id, find_node_fn):
    ym = _yaml()
    sp = pathlib.Path(state_path).expanduser().resolve()
    if not sp.is_file():
        raise SystemExit(f"b graph workflow judge-packet: state file not found: {sp}.")
    st = ym.safe_load(sp.read_text(encoding="utf-8")) or {}
    nd = find_node_fn(st, node_id)
    if nd is None:
        raise SystemExit(f"b graph workflow judge-packet: node {node_id!r} not found.")
    rt_map = _runtime_mapping(st, sp)
    judge_checks = [c for c in (nd.get("verify") or []) if isinstance(c, dict) and c.get("kind") == "judge"]
    rubric_raw = _substitute(str(judge_checks[0]["rubric"]), rt_map) if judge_checks and judge_checks[0].get("rubric") else ""
    rubric_path = pathlib.Path(rubric_raw) if rubric_raw else None
    rubric = {}
    if rubric_path and rubric_path.is_file():
        rubric = ym.safe_load(rubric_path.read_text(encoding="utf-8")) or {}
    input_files = []
    for raw_in in nd.get("inputs") or []:
        p = pathlib.Path(str(raw_in))
        if not p.is_absolute():
            p = (sp.parent / p).resolve()
        input_files.append({"path": str(p), "exists": p.is_file(), "bytes": p.stat().st_size if p.is_file() else 0})
    return {
        "state_file": str(sp),
        "node_id": node_id,
        "label": str(nd.get("label", node_id)),
        "rule": "Run this packet on a fresh subagent from a different model family than the drafter. Quote verbatim evidence before scoring.",
        "inputs": input_files,
        "rubric_file": str(rubric_path) if rubric_path else "",
        "rubric": rubric,
        "required_verdict_schema": {
            "verdict": "pass | retry | escalate",
            "judge_model": "<model-id different from drafter>",
            "evidence": ["<verbatim quote or concrete finding>"],
            "binary_checks": {"<check_id>": True},
            "scores": {"<criterion_id>": 4},
            "root_cause_bucket": "none | instructions | model_behaviour | input_properties | missing_information | step_handoffs",
            "summary": "<one-sentence verdict summary>",
        },
    }


def record_judge_verdict(state_path, node_id, verdict_path, mutate_fn, find_node_fn, actor="judge"):
    vp = pathlib.Path(verdict_path).expanduser().resolve()
    if not vp.is_file():
        raise SystemExit(f"b graph workflow record-judge: verdict file not found: {vp}.")
    data = json.loads(vp.read_text(encoding="utf-8"))
    verdict = str(data.get("verdict", "")).strip()
    if verdict not in ("pass", "retry", "escalate"):
        raise SystemExit("b graph workflow record-judge: verdict must be pass, retry, or escalate.")
    evidence = data.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        raise SystemExit("b graph workflow record-judge: evidence must be a non-empty list of quoted findings.")
    bucket = str(data.get("root_cause_bucket", "none")).strip()
    if bucket not in ROOT_CAUSE_BUCKETS:
        raise SystemExit(f"b graph workflow record-judge: root_cause_bucket must be in {sorted(ROOT_CAUSE_BUCKETS)}.")
    judge_model = str(data.get("judge_model", "")).strip() or actor
    binary = data.get("binary_checks") if isinstance(data.get("binary_checks"), dict) else {}
    scores = data.get("scores") if isinstance(data.get("scores"), dict) else {}
    summary = str(data.get("summary", "")).strip() or str(evidence[0])[:160]

    checks = []
    for k, ok in binary.items():
        checks.append({
            "tier": f"3 · Judge ({k})",
            "state": "pass" if ok else "fail",
            "desc": "Passed binary grounding check." if ok else "Failed binary check; inspect judge-verdict.json evidence.",
        })
    if scores:
        score_str = ", ".join(f"{k}={v}/5" for k, v in scores.items())
        checks.append({"tier": "3 · Judge Rubric", "state": "pass" if verdict == "pass" else "fail", "desc": f"{judge_model}: {score_str}"})
    if not checks:
        checks.append({"tier": "3 · Judge", "state": "pass" if verdict == "pass" else "fail", "desc": summary})

    def _apply(st):
        nd = find_node_fn(st, node_id)
        if nd is None:
            raise SystemExit(f"b graph workflow record-judge: node {node_id!r} not found.")
        prev = str(nd.get("status", "ready"))
        ts = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
        retries = int(nd.get("retries", 0) or 0)
        max_retries = int(nd.get("max_retries", 2) or 2)
        nd["verify_results"] = checks
        nd.pop("lease", None)
        if verdict == "pass":
            nd["status"] = "done"
            outcome = "pass"
            note = f"judge pass ({judge_model}): {summary}"
            nd["note"] = _truncate_note(note)
        elif verdict == "retry" and retries + 1 < max_retries:
            nd["retries"] = retries + 1
            nd["status"] = "fail"
            outcome = "retry"
            note = f"judge retry {retries + 1}/{max_retries} [{bucket}]: {summary}"
            nd["note"] = _truncate_note(note)
        else:
            nd["retries"] = retries + 1
            nd["status"] = "gate"
            outcome = "escalate"
            note = f"judge escalated [{bucket}]: {summary}"
            nd["note"] = _truncate_note(note)
        ev = {
            "ts": ts,
            "node": node_id,
            "from": prev,
            "to": nd["status"],
            "actor": judge_model,
            "note": note,
            "outcome": outcome,
            "root_cause_bucket": bucket,
        }
        return {
            "node": node_id,
            "from": prev,
            "to": nd["status"],
            "outcome": outcome,
            "judge_model": judge_model,
            "root_cause_bucket": bucket,
            "checks": checks,
        }, ev

    return mutate_fn(pathlib.Path(state_path).expanduser().resolve(), _apply, actor=judge_model, dry_run=False)
