"""Unit tests for Mermaid generation and optional Pele SVG export."""

import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parent
B_GRAPH = HERE / "b_graph.py"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import graph_model
import graph_pele

BASE = """meta:
  title: Static Export Test
  lede: Summary
  updated: '2026-12-13'
  pills: {a: b}
sections: []
"""


def run_cli(*args, env=None):
    return subprocess.run(
        [sys.executable, str(B_GRAPH), *args],
        capture_output=True,
        text=True,
        env=env,
    )


class GraphPeleTests(unittest.TestCase):
    def test_model_to_mermaid_stages_edges_escaping_statuses_and_cpm(self):
        st = {
            "meta": {"title": "Pipeline"},
            "layout": [
                {
                    "stage": 'Stage 1: "Setup" & <Init>',
                    "rows": [
                        [
                            {"id": "stage_0", "status": "done", "label": 'Load "raw" & <xml>'},
                            {"id": "step-run", "status": "running", "label": "Run worker", "dependencies": ["stage_0"]},
                            {"id": "end", "status": "ready", "label": "Ready step", "dependencies": ["stage_0"]},
                            {"id": "g1", "status": "gate", "label": "Sign off", "owner": "owner", "dependencies": ["stage_0"]},
                        ],
                    ],
                },
                {
                    "stage": "Stage 2: Finish",
                    "rows": [
                        [
                            {"id": "s1", "status": "stale", "label": "Stale artifact", "dependencies": ["step-run"]},
                            {"id": "b1", "status": "block", "label": "Blocked task", "dependencies": ["g1"]},
                            {"id": "f1", "status": "fail", "label": "Failed check", "dependencies": ["end"]},
                            {"id": "q1", "status": "queue", "label": "Queued tail\nmultiline", "dependencies": ["s1", "b1", "f1"]},
                        ],
                    ],
                },
            ],
        }
        model = graph_model.build_graph_model(st)
        mmd_a = graph_pele.model_to_mermaid(model)
        mmd_b = graph_pele.model_to_mermaid(model)
        self.assertEqual(mmd_a, mmd_b)
        self.assertTrue(mmd_a.startswith("flowchart TD\n"))
        self.assertIn('subgraph sg_stage_0["Stage 1: &quot;Setup&quot; &amp; &lt;Init&gt;"]', mmd_a)
        self.assertIn('subgraph stage_1["Stage 2: Finish"]', mmd_a)
        self.assertIn('stage_0["stage_0: Load &quot;raw&quot; &amp; &lt;xml&gt; [CPM]"]', mmd_a)
        self.assertIn('n_end["end: Ready step [frontier] [CPM]"]', mmd_a)
        self.assertIn('g1["g1: Sign off [frontier] [CPM]"]', mmd_a)
        self.assertIn('q1["q1: Queued tail multiline [CPM]"]', mmd_a)
        self.assertIn("stage_0 --> step_run", mmd_a)
        self.assertIn("stage_0 --> n_end", mmd_a)
        self.assertIn("s1 --> q1", mmd_a)
        for status in graph_pele.STATUS_ORDER:
            self.assertIn(f"classDef {status} ", mmd_a)
            self.assertIn(f" {status}\n", mmd_a)
        self.assertIn("classDef critical ", mmd_a)
        self.assertIn(" critical\n", mmd_a)

    def test_model_to_mermaid_without_stages(self):
        model = {
            "nodes": {
                "a": {"id": "a", "label": "Alpha", "effective_status": "done", "is_frontier": False, "is_critical": True},
                "b": {"id": "b", "label": "Beta", "effective_status": "ready", "is_frontier": True, "is_critical": True},
            },
            "stages": [],
            "edges": [{"from": "a", "to": "b"}],
            "counts": {"all": 2},
        }
        mmd = graph_pele.model_to_mermaid(model)
        self.assertNotIn("subgraph ", mmd)
        self.assertIn('  a["a: Alpha [CPM]"]', mmd)
        self.assertIn('  b["b: Beta [frontier] [CPM]"]', mmd)
        self.assertIn("  a --> b", mmd)

    def test_editorial_style_uses_public_palette(self):
        css = graph_pele.build_pele_style_css()
        self.assertIn("--pele-bg:#FFFFF8", css)
        svg = graph_pele.inject_svg_style("<svg></svg>", title="Demo")
        self.assertIn("<title>Demo</title>", svg)
        self.assertIn("--pele-bg:#FFFFF8", svg)
        with self.assertRaises(graph_pele.PeleExportError):
            graph_pele.accepted_brand("other")

    def test_export_svg_mmd_only_skips_pele(self):
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)
            st = d / "sample.state.yaml"
            st.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: Build
                    rows:
                      - - {id: n1, status: done, label: Compile}
                        - {id: n2, status: ready, label: Test, dependencies: [n1]}
                """), encoding="utf-8")
            env = dict(os.environ, PELE_MODULE_PATH=str(d / "missing-pele.js"))
            r = run_cli("export-svg", str(st), "--mmd-only", "--json", env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
            receipt = json.loads(r.stdout)
            self.assertTrue(receipt["mmd_only"])
            self.assertFalse(receipt["dry_run"])
            self.assertIsNone(receipt["svg_file"])
            self.assertEqual(receipt["brand"], "editorial")
            self.assertEqual(receipt["nodes"], 2)
            self.assertEqual(receipt["stages"], 1)
            self.assertEqual(receipt["edges"], 1)
            default_mmd = d / "sample.mmd"
            self.assertEqual(pathlib.Path(receipt["mmd_file"]), default_mmd.resolve())
            self.assertTrue(default_mmd.is_file())
            self.assertFalse((d / "sample.svg").exists())
            self.assertIn("n1 --> n2", default_mmd.read_text(encoding="utf-8"))

            custom_mmd = d / "nested" / "custom.mmd"
            r2 = run_cli("export-svg", str(st), "--mmd-only", "--mmd", str(custom_mmd), "--brand", "editorial", env=env)
            self.assertEqual(r2.returncode, 0, r2.stderr)
            self.assertTrue(custom_mmd.is_file())
            self.assertIn("exported mermaid custom.mmd", r2.stdout)

            r_dry = run_cli("export-svg", str(st), "--mmd-only", "--dry-run", "--json", env=env)
            self.assertEqual(r_dry.returncode, 0, r_dry.stderr)
            dry = json.loads(r_dry.stdout)
            self.assertTrue(dry["dry_run"])
            self.assertTrue(dry["mmd_only"])
            self.assertEqual(pathlib.Path(dry["mmd_file"]), default_mmd.resolve())

    def test_export_svg_dry_run_skips_node(self):
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)
            st = d / "programme.state.yaml"
            st.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: Discovery
                    rows:
                      - - {id: d1, status: done, label: Gather data}
                        - {id: d2, status: ready, label: Review metrics, dependencies: [d1]}
                """), encoding="utf-8")
            env = dict(os.environ, PELE_MODULE_PATH=str(d / "missing-pele.js"))
            r = run_cli("export-svg", str(st), "--dry-run", "--json", env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
            receipt = json.loads(r.stdout)
            self.assertTrue(receipt["dry_run"])
            self.assertFalse(receipt["mmd_only"])
            self.assertEqual(receipt["brand"], "editorial")
            self.assertEqual(pathlib.Path(receipt["svg_file"]), (d / "programme.svg").resolve())
            self.assertFalse((d / "programme.svg").exists())

    def test_export_svg_full_pele_render_when_installed(self):
        if shutil.which("node") is None:
            self.skipTest("Node is not installed")
        saved = os.environ.get("PELE_MODULE_PATH")
        os.environ.pop("PELE_MODULE_PATH", None)
        try:
            try:
                graph_pele.resolve_pele_path()
            except graph_pele.PeleExportError:
                self.skipTest("Pele is optional and is not installed")
        finally:
            if saved is None:
                os.environ.pop("PELE_MODULE_PATH", None)
            else:
                os.environ["PELE_MODULE_PATH"] = saved
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)
            st = d / "programme.state.yaml"
            st.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: Discovery
                    rows:
                      - - {id: d1, status: done, label: Gather data}
                        - {id: d2, status: running, label: Review metrics, dependencies: [d1]}
                  - stage: Delivery
                    rows:
                      - - {id: g1, status: gate, label: Sign off, owner: owner, dependencies: [d2]}
                        - {id: p1, status: queue, label: Publish pack, dependencies: [g1]}
                """), encoding="utf-8")
            r = run_cli("export-svg", str(st), "--json")
            self.assertEqual(r.returncode, 0, r.stderr)
            receipt = json.loads(r.stdout)
            self.assertFalse(receipt["mmd_only"])
            self.assertEqual(receipt["brand"], "editorial")
            svg_text = pathlib.Path(receipt["svg_file"]).read_text(encoding="utf-8")
            root = ET.fromstring(svg_text)
            self.assertTrue(root.tag.endswith("svg"))
            self.assertIn("--pele-bg:#FFFFF8", svg_text)
            self.assertIn("Gather data", svg_text)

    def test_export_svg_error_exit_codes(self):
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)

            r_missing = run_cli("export-svg", str(d / "nope.state.yaml"))
            self.assertEqual(r_missing.returncode, 1)
            self.assertIn("not found", r_missing.stderr)

            bad_yaml = d / "bad.state.yaml"
            bad_yaml.write_text("meta:\n  title: [unterminated\n", encoding="utf-8")
            r_bad = run_cli("export-svg", str(bad_yaml))
            self.assertEqual(r_bad.returncode, 1)
            self.assertIn("parse YAML", r_bad.stderr)

            non_map = d / "list.state.yaml"
            non_map.write_text("- item1\n- item2\n", encoding="utf-8")
            r_non_map = run_cli("export-svg", str(non_map))
            self.assertEqual(r_non_map.returncode, 1)
            self.assertIn("layout", r_non_map.stderr)

            cyc = d / "cycle.state.yaml"
            cyc.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: S
                    rows:
                      - - {id: a, status: ready, label: A, dependencies: [b]}
                        - {id: b, status: ready, label: B, dependencies: [a]}
                """), encoding="utf-8")
            r_cyc = run_cli("export-svg", str(cyc))
            self.assertEqual(r_cyc.returncode, 1)
            self.assertIn("cycle", r_cyc.stderr)

            valid = d / "valid.state.yaml"
            valid.write_text(BASE + textwrap.dedent("""\
                layout:
                  - stage: S
                    rows:
                      - - {id: a, status: done, label: A}
                """), encoding="utf-8")
            env_bad_pele = dict(os.environ, PELE_MODULE_PATH=str(d / "no-pele.js"))
            r_pele = run_cli("export-svg", str(valid), env=env_bad_pele)
            self.assertEqual(r_pele.returncode, 1)
            self.assertIn("PELE_MODULE_PATH", r_pele.stderr)

            r_brand = run_cli("export-svg", str(valid), "--brand", "other", "--mmd-only")
            self.assertEqual(r_brand.returncode, 1)
            self.assertIn("editorial", r_brand.stderr)


if __name__ == "__main__":
    unittest.main()
