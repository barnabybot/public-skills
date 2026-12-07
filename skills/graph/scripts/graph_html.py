"""HTML and SVG rendering helpers for render-graph.py."""

import json
import pathlib

_ASSETS = pathlib.Path(__file__).resolve().parent / "assets"
V3_CSS = (
    (_ASSETS / "v3_theme.css").read_text(encoding="utf-8").rstrip("\n")
    + "\n"
    + (_ASSETS / "v3_components.css").read_text(encoding="utf-8").rstrip("\n")
)
V3_JS = (
    (_ASSETS / "v3_inspector.js").read_text(encoding="utf-8").rstrip("\n")
    + "\n"
    + (_ASSETS / "v3_app.js").read_text(encoding="utf-8").rstrip("\n")
)

LEGEND = [
    ("done", "done"),
    ("running", "running — claimed by active worker"),
    ("ready", "ready / frontier"),
    ("fail", "rejected"),
    ("block", "blocked"),
    ("queue", "queued"),
    ("gate", "gate — explicit human GO"),
    ("stale", "stale — inputs moved after output was written"),
]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def safe_json_embed(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def palette_css(m):
    out = ""
    light, dark = m.get("palette"), m.get("palette_dark")
    if light:
        out += "\n  :root{" + "".join(f"--{k}:{v};" for k, v in light.items()) + "}"
    if dark:
        out += ("\n  @media (prefers-color-scheme:dark){:root{"
                + "".join(f"--{k}:{v};" for k, v in dark.items()) + "}}")
    return out


def format_cell(val, col_idx):
    s = str(val).replace("overflow-wrap:anywhere", "overflow-wrap:break-word")
    if col_idx == 0 and "<br>" in s:
        head, tail = s.split("<br>", 1)
        s = f'{head}<br><span class="cell-sub">{tail}</span>'
    return s


def render_section_v3(sec, idx):
    t = str(sec.get("title", "Section"))
    kind = str(sec.get("kind", "table"))
    is_open = "open" if (kind == "callout" or idx < 2) else ""
    cls = "sec-card callout-sec" if kind == "callout" else "sec-card"
    if kind == "list":
        items = "\n".join(f"  <li>{i}</li>" for i in (sec.get("items") or []))
        count_lbl = f"{len(sec.get('items') or [])} items"
        body = f'<ul class="lim">\n{items}\n</ul>'
    elif kind == "callout":
        rows = "\n".join(
            f"  <tr><td>{format_cell(a, 0)}</td><td>{format_cell(b, 1)}</td></tr>"
            for a, b in (sec.get("rows") or [])
        )
        count_lbl = f"{len(sec.get('rows') or [])} notes"
        body = f"<table>\n{rows}\n</table>"
    else:
        head = "".join(f"<th>{h}</th>" for h in (sec.get("head") or []))
        rows = "\n".join(
            "  <tr>" + "".join(f"<td>{format_cell(c, ci)}</td>" for ci, c in enumerate(r)) + "</tr>"
            for r in (sec.get("rows") or [])
        )
        count_lbl = f"{len(sec.get('rows') or [])} rows"
        body = f'<table>\n<thead><tr>{head}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n</table>'
    return (
        f'<details class="{cls}" {is_open}>\n'
        f'  <summary class="sec-summary"><span>{t}</span><span class="badge" style="white-space:nowrap;flex-shrink:0">{count_lbl}</span></summary>\n'
        f'  <div class="sec-body">{body}</div>\n'
        f'</details>'
    )


def build_v3_page(st, state_name, events_name, n_events, model, events_log=None):
    meta = st.get("meta", {})
    sections = st.get("sections", [])
    nodes_map = model["nodes"]
    stages_out = model["stages"]
    edges = model["edges"]
    counts = model["counts"]
    has_deps = any(len(n.get("dependencies") or []) > 0 for n in nodes_map.values())
    default_view = "dag" if has_deps else "stages"

    hot = set(meta.get("pills_hot") or [])
    pills_list = [
        f'<span class="pill{" hot" if k in hot else ""}">{esc(str(k))}: <b>{esc(str(v))}</b></span>'
        for k, v in (meta.get("pills") or {}).items()
    ]
    if meta.get("updated") and "updated" not in (meta.get("pills") or {}):
        pills_list.append(f'<span class="pill">updated: <b>{esc(str(meta["updated"]))}</b></span>')
    pills_html = "\n      ".join(pills_list)

    sections_html = "\n".join(render_section_v3(s, idx) for idx, s in enumerate(sections))
    sr_groups = "\n".join(
        f'  <g class="s-{rec["effective_status"]}"><title>{esc(nid)}: {esc(rec["label"])}</title></g>'
        for nid, rec in nodes_map.items()
    )
    payload = safe_json_embed({
        "state_name": state_name,
        "default_view": default_view,
        "nodes": nodes_map,
        "stages": stages_out,
        "edges": edges,
        "events": events_log or [],
    })

    brand_name = str(meta.get("brand") or "editorial").strip().lower()
    import graph_brand
    brand_css = graph_brand.brand_css_block(brand_name)

    return f"""<!doctype html>
<html lang="en-GB" data-graph-brand="{esc(brand_name)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(meta.get("title", "Verifiable Execution Graph Studio"))}</title>
<style id="graph-brand-tokens">{brand_css}</style>
<style>{V3_CSS}{palette_css(meta)}</style>
</head>
<body>
<main class="shell">
  <header class="topbar">
    <div>
      <h1>{esc(meta.get("title", "Verifiable Execution Graph Studio"))}</h1>
      <p class="lede">{meta.get("lede", "")}</p>
    </div>
    <div class="pills">
      {pills_html}
      <span class="pill">{esc(state_name)}</span>
    </div>
  </header>

  <section class="control-bar" aria-label="Graph analysis controls">
    <div class="btn-group">
      <div class="views" role="tablist" aria-label="Graph view mode">
        <button type="button" class="view-btn{" active" if default_view == "dag" else ""}" data-view="dag">DAG Studio</button>
        <button type="button" class="view-btn{" active" if default_view == "stages" else ""}" data-view="stages">Stages</button>
        <button type="button" class="view-btn" data-view="ledger">Ledger</button>
      </div>
      <button type="button" class="ctrl-btn" id="btn-crit" aria-pressed="true">Critical path (CPM)</button>
      <button type="button" class="ctrl-btn" id="btn-cone" aria-pressed="false">Focus cone</button>
    </div>
    <div class="btn-group">
      <button type="button" class="ctrl-btn sim-warn" id="btn-sim-stale" aria-pressed="false">Simulate input drift</button>
      <button type="button" class="ctrl-btn sim-slip" id="btn-sim-slip" aria-pressed="false">What-if slip (+14d)</button>
      <input type="search" id="search-input" class="search-input" placeholder="Search id, owner, file">
      <button type="button" class="ctrl-btn" id="btn-edge-mode">Edges: All</button>
    </div>
  </section>

  <section class="filter-bar" aria-label="Status filters">
    <div class="filters">
      <button type="button" class="filter-btn active" data-filter="all">All <span class="cnt">{counts['all']}</span></button>
      <button type="button" class="filter-btn fb-frontier" data-filter="frontier"><span class="sw"></span>Frontier <span class="cnt">{counts['frontier']}</span></button>
      <button type="button" class="filter-btn fb-running" data-filter="running"><span class="sw"></span>Running <span class="cnt">{counts.get('running', 0)}</span></button>
      <button type="button" class="filter-btn fb-gate" data-filter="gate"><span class="sw"></span>Gate <span class="cnt">{counts['gate']}</span></button>
      <button type="button" class="filter-btn fb-ready" data-filter="ready"><span class="sw"></span>Ready <span class="cnt">{counts['ready']}</span></button>
      <button type="button" class="filter-btn fb-stale" data-filter="stale"><span class="sw"></span>Stale <span class="cnt">{counts['stale']}</span></button>
      <button type="button" class="filter-btn fb-block" data-filter="block"><span class="sw"></span>Block <span class="cnt">{counts['block']}</span></button>
      <button type="button" class="filter-btn fb-done" data-filter="done"><span class="sw"></span>Done <span class="cnt">{counts['done']}</span></button>
    </div>
    <div class="btn-group">
      <button type="button" class="ctrl-btn" id="btn-fold-done">Fold Done</button>
      <button type="button" class="ctrl-btn" id="btn-expand-all">Expand All</button>
    </div>
  </section>

  <div class="banner-note" id="sim-banner">
    <span id="sim-text">Click any node to inspect its 3-tier verification ladder, lease, and downstream blast radius.</span>
    <span class="mono num" id="sim-metric"></span>
  </div>

  <div class="studio-grid" id="workspace">
    <section class="dag-frame" aria-label="Graph canvas">
      <div class="dag-hdr">
        <span id="view-meta">Auto-computed topological layers (all cross-stage edges rendered)</span>
        <div class="legend-inline">
          <span class="leg-item"><span class="dot d-done"></span>Done</span>
          <span class="leg-item"><span class="dot d-running"></span>Running</span>
          <span class="leg-item"><span class="dot d-ready"></span>Ready</span>
          <span class="leg-item"><span class="dot d-gate"></span>Gate</span>
          <span class="leg-item"><span class="dot d-stale"></span>Stale</span>
        </div>
      </div>
      <div class="graph-board" id="graph-board" aria-label="{esc(meta.get('aria', 'Dependency graph of the programme workflow.'))}"></div>
    </section>
    <aside class="inspector" id="inspector" aria-label="Node verification inspector"></aside>
  </div>

  <section class="patch-bar" id="patch-bar" style="display:none" aria-label="Staged decision patch">
    <strong class="patch-title">Staged Decisions (<span id="staged-count">0</span>)</strong>
    <code class="patch-cmd" id="patch-cmd"></code>
    <button type="button" class="ctrl-btn" id="btn-copy-patch" aria-pressed="true">Copy Apply Command</button>
    <button type="button" class="ctrl-btn" id="btn-clear-patch">Clear</button>
  </section>

  <section class="replay-bar" id="replay-bar" style="display:none" aria-label="Event log replay">
    <strong class="replay-title">Event Replay</strong>
    <span class="cnt" id="replay-pos">Live</span>
    <input type="range" id="replay-range" class="replay-range" min="0" max="0" value="0" aria-label="Scrub logged transitions">
    <span class="replay-stamp" id="replay-stamp"></span>
  </section>

  <svg class="sr-status-index" style="display:none" aria-hidden="true">
{sr_groups}
  </svg>

  <section class="sections">{sections_html}</section>

  <footer>
    <span>Generated by <code>b graph render</code> from <code>{esc(state_name)}</code> ({n_events} transitions logged in <code>{esc(events_name)}</code>).</span>
    <span>Updated {esc(str(meta.get("updated", "")))}</span>
  </footer>
</main>
<script>window.GRAPH_DATA = {payload};</script>
<script>{V3_JS}</script>
</body>
</html>
"""
