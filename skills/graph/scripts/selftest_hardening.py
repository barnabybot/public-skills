"""Hardening checks for render-graph.py: hardcoded user paths and FRONTIER pill width."""

import textwrap


def run_hardening_checks(d, run, write, check, rg, base):
    s_bad_src = write(d, "bad-src.state.yaml", textwrap.dedent("""\
        derive:
          sources: {M: /Users/alice/data/m.json}
        """) + base + textwrap.dedent("""\
        layout:
          - stage: S
            rows:
              - - {id: a, status: done, label: L, sub: x}
        """))
    r = run(s_bad_src)
    check("derive.sources rejects hardcoded /Users/<name>/ path",
          r.returncode != 0
          and "hardcoded user path not allowed" in (r.stdout + r.stderr)
          and not (d / "bad-src.html").exists(),
          r.stdout + r.stderr)

    s_bad_hook = write(d, "bad-hook.state.yaml", textwrap.dedent("""\
        derive:
          hooks: {H: '/Users/alice/scripts/hook.py:main'}
        """) + base + textwrap.dedent("""\
        layout:
          - stage: S
            rows:
              - - {id: a, status: done, label: L, sub: x}
        """))
    r = run(s_bad_hook)
    check("derive.hooks rejects hardcoded /Users/<name>/ path",
          r.returncode != 0
          and "hardcoded user path not allowed" in (r.stdout + r.stderr)
          and not (d / "bad-hook.html").exists(),
          r.stdout + r.stderr)

    s_bad_chk = write(d, "bad-chk.state.yaml", textwrap.dedent("""\
        derive:
          sources: {M: m.json}
          checks: ["'/Users/alice/x' != ''"]
        """) + base + textwrap.dedent("""\
        layout:
          - stage: S
            rows:
              - - {id: a, status: done, label: L, sub: x}
        """))
    r = run(s_bad_chk)
    check("derive.checks rejects hardcoded /Users/<name>/ path",
          r.returncode != 0
          and "hardcoded user path not allowed" in (r.stdout + r.stderr)
          and not (d / "bad-chk.html").exists(),
          r.stdout + r.stderr)

    s_bad_spec = write(d, "bad-spec.state.yaml", base.replace(
        "pills: {a: b}", "pills: {a: b}\n  spec: /Users/alice/docs/spec.md"
    ) + textwrap.dedent("""\
        layout:
          - stage: S
            rows:
              - - {id: a, status: done, label: L, sub: x}
        """))
    r = run(s_bad_spec)
    check("meta.spec rejects hardcoded /Users/<name>/ path",
          r.returncode != 0
          and "hardcoded user path not allowed" in (r.stdout + r.stderr)
          and not (d / "bad-spec.html").exists(),
          r.stdout + r.stderr)

    s_rel_ok = write(d, "rel-ok.state.yaml", base.replace(
        "pills: {a: b}", "pills: {a: b}\n  spec: ../docs/spec.md"
    ) + textwrap.dedent("""\
        layout:
          - stage: S
            rows:
              - - id: a
                  status: done
                  label: Relative ok
                  sub: x
                  note: Reject /Users/<name>/ prose note
                  spec: docs/node.md
                  touches: [skills/a.py]
        """))
    r = run(s_rel_ok)
    check("relative spec paths and prose note mentions remain valid",
          r.returncode == 0 and (d / "rel-ok.html").exists(), r.stdout + r.stderr)

    mid_label = "Review Release Package"
    label_px = rg.text_px(mid_label, "label")
    assert 246 - rg.MARGIN_PX - rg.FRONTIER_PILL_PX < label_px < 246 - rg.MARGIN_PX, (
        f"label_px={label_px:.1f} must sit between frontier and non-frontier budgets"
    )
    s_front_done = write(d, "front-done.state.yaml",
                         base.replace("pills: {a: b}", "pills: {a: b}\n  width_check: break")
                         + textwrap.dedent(f"""\
        layout:
          - stage: S
            rows:
              - - {{id: a, status: done, label: '{mid_label}', sub: ok}}
                - {{id: b, status: done, label: B, sub: ok}}
                - {{id: c, status: done, label: C, sub: ok}}
                - {{id: d, status: done, label: D, sub: ok}}
        """))
    r = run(s_front_done)
    check("non-frontier card fits full label budget without FRONTIER pill deduction",
          r.returncode == 0 and (d / "front-done.html").exists(), r.stdout + r.stderr)

    s_front_ready = write(d, "front-ready.state.yaml",
                          base.replace("pills: {a: b}", "pills: {a: b}\n  width_check: break")
                          + textwrap.dedent(f"""\
        layout:
          - stage: S
            rows:
              - - {{id: a, status: ready, label: '{mid_label}', sub: ok}}
                - {{id: b, status: done, label: B, sub: ok}}
                - {{id: c, status: done, label: C, sub: ok}}
                - {{id: d, status: done, label: D, sub: ok}}
        """))
    r = run(s_front_ready)
    check("frontier card reserves FRONTIER pill width and breaks when label overflows",
          r.returncode != 0
          and "would overflow its box" in (r.stdout + r.stderr)
          and not (d / "front-ready.html").exists(),
          r.stdout + r.stderr)

    s_front_short = write(d, "front-short.state.yaml",
                          base.replace("pills: {a: b}", "pills: {a: b}\n  width_check: break")
                          + textwrap.dedent("""\
        layout:
          - stage: S
            rows:
              - - {id: a, status: ready, label: 'Release Pack', sub: ok}
                - {id: b, status: done, label: B, sub: ok}
                - {id: c, status: done, label: C, sub: ok}
                - {id: d, status: done, label: D, sub: ok}
        """))
    r = run(s_front_short)
    check("short frontier label fits within budget minus FRONTIER pill width",
          r.returncode == 0 and (d / "front-short.html").exists(), r.stdout + r.stderr)
