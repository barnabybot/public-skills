"""Unit tests for b_graph.py, DAG invariants, transitive staleness, declarative checks, and v3 renderer."""

import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = pathlib.Path(__file__).resolve().parent
B_GRAPH = HERE / "b_graph.py"
RENDER = HERE / "render-graph.py"

BASE = """meta:
  title: Test Graph
  lede: Summary
  updated: '2026-12-06'
  pills: {a: b}
sections: []
"""


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(B_GRAPH), *args],
        capture_output=True,
        text=True,
    )


class GraphV2Tests(unittest.TestCase):
    def test_lint_rejects_cycles_duplicates_dangling_and_bad_status(self):
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)
            cyc = d / "cyc.state.yaml"
            cyc.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: S
                    rows:
                      - - {id: a, status: ready, label: A, dependencies: [b]}
                        - {id: b, status: ready, label: B, dependencies: [a]}
                """), encoding="utf-8")
            r = run_cli("lint", str(cyc), "--json")
            self.assertEqual(r.returncode, 1)
            data = json.loads(r.stdout)
            self.assertFalse(data["ok"])
            self.assertTrue(any("cycle" in e for e in data["errors"]), data)

            bad = d / "bad.state.yaml"
            bad.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: S
                    rows:
                      - - {id: a, status: bogus, label: A, dependencies: [missing]}
                        - {id: a, status: done, label: Dup}
                """), encoding="utf-8")
            r2 = run_cli("lint", str(bad), "--json")
            self.assertEqual(r2.returncode, 1)
            errs = json.loads(r2.stdout)["errors"]
            self.assertTrue(any("duplicate node id" in e for e in errs), errs)
            self.assertTrue(any("invalid status" in e for e in errs), errs)
            self.assertTrue(any("missing dependency" in e for e in errs), errs)

    def test_top_level_edges_and_declarative_checks(self):
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)
            data_file = d / "data.json"
            data_file.write_text(json.dumps({"count": 5}), encoding="utf-8")
            digest = hashlib.sha256(data_file.read_bytes()).hexdigest()
            st = d / "decl.state.yaml"
            st.write_text(textwrap.dedent(f"""\
                derive:
                  sources: {{D: data.json}}
                  checks:
                    - {{sha256_file: data.json, expected: '{digest}'}}
                    - {{exists: data.json}}
                    - {{json_path: D.count, gte: 5}}
                """) + BASE + textwrap.dedent("""\
                edges:
                  - {from: root, to: child}
                layout:
                  - stage: S
                    rows:
                      - - {id: root, status: done, label: Root}
                        - {id: child, status: queue, label: Child, owner: agent}
                """), encoding="utf-8")
            r = run_cli("frontier", str(st), "--json")
            self.assertEqual(r.returncode, 0, r.stderr)
            fdata = json.loads(r.stdout)
            self.assertEqual([n["id"] for n in fdata["actionable"]], ["child"])

            data_file.write_text(json.dumps({"count": 9}), encoding="utf-8")
            r_fail = run_cli("render", str(st))
            self.assertNotEqual(r_fail.returncode, 0)
            self.assertIn("sha256 mismatch", r_fail.stdout + r_fail.stderr)

    def test_transitive_staleness_across_done_chain(self):
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)
            (d / "in.txt").write_text("v1", encoding="utf-8")
            (d / "out.txt").write_text("built", encoding="utf-8")
            st = d / "chain.state.yaml"
            st.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: S
                    rows:
                      - - {id: n1, status: done, label: Step 1, output: out.txt, inputs: [in.txt]}
                        - {id: n2, status: done, label: Step 2, dependencies: [n1]}
                        - {id: n3, status: done, label: Step 3, dependencies: [n2]}
                """), encoding="utf-8")
            self.assertEqual(run_cli("render", str(st)).returncode, 0)
            (d / "in.txt").write_text("v2", encoding="utf-8")
            r = run_cli("frontier", str(st), "--json")
            self.assertEqual(r.returncode, 0, r.stderr)
            counts = json.loads(r.stdout)["counts"]
            self.assertEqual(counts["stale"], 3)

    def test_claim_collision_complete_decide_and_replay(self):
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)
            st = d / "ops.state.yaml"
            st.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: S
                    rows:
                      - - {id: w1, status: ready, label: Worker 1, owner: agent, touches: [src/shared.py]}
                        - {id: w2, status: ready, label: Worker 2, owner: agent, touches: [src/shared.py]}
                        - {id: g1, status: gate, label: Human Gate, owner: owner, dependencies: [w1]}
                """), encoding="utf-8")
            r_dry = run_cli("claim", str(st), "w1", "--worker", "model-a", "--dry-run", "--json")
            self.assertEqual(r_dry.returncode, 0, r_dry.stderr)
            self.assertTrue(json.loads(r_dry.stdout)["dry_run"])

            r1 = run_cli("claim", str(st), "w1", "--worker", "model-a", "--worktree", "wt-1", "--json")
            self.assertEqual(r1.returncode, 0, r1.stderr)

            r_clash = run_cli("claim", str(st), "w2", "--worker", "model-b")
            self.assertNotEqual(r_clash.returncode, 0)
            self.assertIn("touch-lock collision", r_clash.stdout + r_clash.stderr)

            r_done = run_cli("complete", str(st), "w1", "--actor", "model-a", "--note", "pytest green", "--json")
            self.assertEqual(r_done.returncode, 0, r_done.stderr)

            r_dec = run_cli("decide", str(st), "g1", "--ruling", "approve", "--actor", "owner", "--note", "Ship it", "--json")
            self.assertEqual(r_dec.returncode, 0, r_dec.stderr)
            self.assertEqual(json.loads(r_dec.stdout)["to"], "done")

            r_rep = run_cli("replay", str(st), "--json")
            self.assertEqual(r_rep.returncode, 0, r_rep.stderr)
            events = json.loads(r_rep.stdout)["events"]
            self.assertTrue(any(ev.get("ruling") == "approve" and ev.get("note") == "Ship it" for ev in events), events)

            html = (d / "ops.html").read_text(encoding="utf-8")
            self.assertIn('data-graph-brand="editorial"', html)
            self.assertIn("data-view=\"dag\"", html)
            self.assertIn("data-view=\"ledger\"", html)

    def test_portfolio_and_import_md(self):
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)
            live = d / "live.state.yaml"
            live.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: S
                    rows:
                      - - {id: g1, status: gate, label: Approve launch, owner: owner}
                        - {id: d1, status: queue, label: Launch, dependencies: [g1]}
                """), encoding="utf-8")
            snap = d / "2026-10-17 Before snapshot.state.yaml"
            snap.write_text(live.read_text(encoding="utf-8"), encoding="utf-8")

            port_html = d / "portfolio.html"
            r = run_cli("portfolio", "--roots", str(d), "--html", str(port_html), "--json")
            self.assertEqual(r.returncode, 0, r.stderr)
            pdata = json.loads(r.stdout)
            self.assertEqual(pdata["graph_count"], 1)
            self.assertEqual(len(pdata["gates"]), 1)
            self.assertEqual(pdata["gates"][0]["downstream_count"], 1)
            self.assertTrue(port_html.is_file())

            md = d / "02 Action Tracker.md"
            md.write_text(textwrap.dedent("""\
                Action Tracker
                ==============

                | ID | Action | Owner | Status | Depends |
                |---|---|---|---|---|
                | A01 | Collect trial balance | Finance | Done | |
                | A02 | Partner sign-off | Owner | Awaiting Approval | A01 |
                """), encoding="utf-8")
            out_yaml = d / "projected.state.yaml"
            r_md = run_cli("import-md", str(md), "--out", str(out_yaml), "--json")
            self.assertEqual(r_md.returncode, 0, r_md.stderr)
            self.assertTrue(out_yaml.is_file())
            r_lint = run_cli("lint", str(out_yaml), "--json")
            self.assertEqual(r_lint.returncode, 0, r_lint.stderr)

    def test_portfolio_filtering_dedupe_completed_and_inbox_html(self):
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)
            active_old = d / "2026-10-12 Programme work graph.state.yaml"
            active_new = d / "2026-11-22 Programme work graph.state.yaml"
            body = BASE + textwrap.dedent("""\
                layout:
                  - stage: S
                    rows:
                      - - {id: g1, status: gate, label: Approve launch, owner: owner, note: Check budget}
                        - {id: d1, status: queue, label: Launch, dependencies: [g1]}
                """)
            active_old.write_text(body, encoding="utf-8")
            active_new.write_text(body, encoding="utf-8")

            done_graph = d / "finished.state.yaml"
            done_graph.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: S
                    rows:
                      - - {id: x1, status: done, label: Finished}
                """), encoding="utf-8")

            opt_out = d / "scratch-plan.state.yaml"
            opt_out.write_text(textwrap.dedent("""\
                meta:
                  title: Scratch Plan
                  lede: Opt out
                  updated: '2026-12-06'
                  portfolio: false
                  pills: {a: b}
                sections: []
                layout:
                  - stage: S
                    rows:
                      - - {id: g2, status: gate, label: Hidden gate}
                """), encoding="utf-8")

            tpl_dir = d / "templates"
            tpl_dir.mkdir()
            (tpl_dir / "proposal.state.yaml").write_text(body, encoding="utf-8")
            wt_dir = d / "repo-wt"
            wt_dir.mkdir()
            (wt_dir / "dup.state.yaml").write_text(body, encoding="utf-8")
            (d / "2026-10-24 Seed verification.state.yaml").write_text(body, encoding="utf-8")

            port_html = d / "portfolio.html"
            r = run_cli("portfolio", "--roots", str(d), "--html", str(port_html), "--json")
            self.assertEqual(r.returncode, 0, r.stderr)
            pdata = json.loads(r.stdout)
            self.assertEqual(pdata["graph_count"], 1)
            self.assertEqual(pdata["completed_count"], 1)
            self.assertGreaterEqual(pdata["excluded_count"], 4)
            self.assertEqual(pdata["programmes"][0]["state_file"], str(active_new.resolve()))
            self.assertEqual(len(pdata["gates"]), 1)
            self.assertEqual(pdata["gates"][0]["note"], "Check budget")
            html = port_html.read_text(encoding="utf-8")
            self.assertIn("Portfolio Gate Inbox", html)
            self.assertIn('id="portfolio-data"', html)
            self.assertIn('id="gate-inspector"', html)
            self.assertIn('data-graph-brand="editorial"', html)
            self.assertIn('id="graph-brand-tokens"', html)
            self.assertIn("#FFFFF8", html)
            self.assertIn("#D43F37", html)

            r_done = run_cli("portfolio", "--roots", str(d), "--include-done", "--json")
            self.assertEqual(r_done.returncode, 0, r_done.stderr)
            self.assertEqual(json.loads(r_done.stdout)["graph_count"], 2)

            r_all = run_cli("portfolio", "--roots", str(d), "--all", "--include-done", "--json")
            self.assertEqual(r_all.returncode, 0, r_all.stderr)
            self.assertEqual(json.loads(r_all.stdout)["graph_count"], 6)

    def test_editorial_brand_token_resolution(self):
        sys.path.insert(0, str(HERE))
        import graph_brand

        house = graph_brand.resolve_brand("editorial")
        self.assertEqual(house["brand"], "editorial")
        self.assertEqual(house["light"]["paper"].upper(), "#FFFFF8")
        self.assertEqual(house["light"]["accent"].upper(), "#D43F37")
        self.assertEqual(house["dark"]["paper"].upper(), "#121212")

    def test_script_tag_escaping_in_rendered_html(self):
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)
            st = d / "esc.state.yaml"
            st.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: S
                    rows:
                      - - {id: a, status: done, label: 'Safe </script> label', sub: ok}
                """), encoding="utf-8")
            r = run_cli("render", str(st))
            self.assertEqual(r.returncode, 0, r.stderr)
            html = (d / "esc.html").read_text(encoding="utf-8")
            self.assertIn("<\\/script>", html)


if __name__ == "__main__":
    unittest.main()
