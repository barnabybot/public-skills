#!/usr/bin/env python3

from __future__ import annotations

import json
import selectors
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

SCRIPT = Path(__file__).with_name("local_preview.py")
HTML = """<!DOCTYPE html>
<html lang="en">
<head><link rel="stylesheet" href="page.css"></head>
<body><p>Preview page</p></body>
</html>
"""
CSS = "p { color: #222222; }\n"


class LocalPreviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.html = root / "page.html"
        self.css = root / "page.css"
        self.html.write_text(HTML, encoding="utf-8")
        self.css.write_text(CSS, encoding="utf-8")
        self.procs: list[subprocess.Popen[str]] = []
        self.addCleanup(self.stop_procs)

    def stop_procs(self) -> None:
        for proc in self.procs:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=3)
            if proc.stdout is not None:
                proc.stdout.close()
            if proc.stderr is not None:
                proc.stderr.close()

    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )

    def start_serve(self, *args: str) -> tuple[subprocess.Popen[str], str]:
        proc = subprocess.Popen(
            [sys.executable, str(SCRIPT), "serve", str(self.html), *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        self.procs.append(proc)
        return proc, self.read_line(proc)

    def read_line(self, proc: subprocess.Popen[str]) -> str:
        assert proc.stdout is not None
        watcher = selectors.DefaultSelector()
        watcher.register(proc.stdout, selectors.EVENT_READ)
        ready = watcher.select(5)
        watcher.close()
        if not ready:
            err = proc.stderr.read() if proc.stderr is not None else ""
            proc.kill()
            self.fail(f"server produced no URL line: {err}")
        return proc.stdout.readline()

    def fetch(self, url: str) -> tuple[int, bytes]:
        last: Exception | None = None
        for _ in range(30):
            try:
                with urllib.request.urlopen(url, timeout=2) as response:
                    return response.status, response.read()
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
                last = exc
                time.sleep(0.05)
        self.fail(f"fetch failed for {url}: {last}")

    def test_serve_resolves_html_and_sibling_css(self) -> None:
        _proc, line = self.start_serve("--json")
        payload = json.loads(line)
        self.assertEqual(payload["host"], "127.0.0.1")
        self.assertFalse(payload["dry_run"])
        self.assertEqual(payload["file"], "page.html")
        self.assertEqual(payload["root"], str(self.html.resolve().parent))
        self.assertTrue(payload["url"].startswith("http://127.0.0.1:"))
        self.assertTrue(payload["url"].endswith("/page.html"))

        status, body = self.fetch(payload["url"])
        self.assertEqual(status, 200)
        self.assertEqual(body.decode("utf-8"), HTML)

        css_url = payload["url"].rsplit("/", 1)[0] + "/page.css"
        status, css_body = self.fetch(css_url)
        self.assertEqual(status, 200)
        self.assertEqual(css_body.decode("utf-8"), CSS)

    def test_plain_url_serves_the_same_page(self) -> None:
        _proc, line = self.start_serve()
        url = line.strip()
        self.assertTrue(url.startswith("http://127.0.0.1:"))
        self.assertTrue(url.endswith("/page.html"))
        status, body = self.fetch(url)
        self.assertEqual(status, 200)
        self.assertEqual(body.decode("utf-8"), HTML)

    def test_dry_run_prints_url_and_exits(self) -> None:
        proc = self.run_cli(
            "serve",
            str(self.html),
            "--dry-run",
            "--port",
            "9",
            "--json",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["dry_run"], True)
        self.assertEqual(payload["url"], "http://127.0.0.1:9/page.html")
        self.assertEqual(payload["port"], 9)
        self.assertEqual(payload["file"], "page.html")
        self.assertEqual(payload["host"], "127.0.0.1")

    def test_dry_run_without_port_omits_the_url(self) -> None:
        proc = self.run_cli("serve", str(self.html), "--dry-run", "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["dry_run"], True)
        self.assertIsNone(payload["url"])
        self.assertIsNone(payload["port"])
        self.assertEqual(payload["file"], "page.html")

    def test_missing_file_exits_2_with_guidance(self) -> None:
        missing = Path(self.tmp.name) / "missing.html"
        proc = self.run_cli("serve", str(missing))
        self.assertEqual(proc.returncode, 2)
        self.assertIn("existing HTML file", proc.stderr)
        self.assertIn("local_preview.py serve ./page.html", proc.stderr)

    def test_directory_exits_2_with_guidance(self) -> None:
        proc = self.run_cli("serve", self.tmp.name)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("HTML file itself", proc.stderr)
        self.assertIn("local_preview.py serve ./page.html", proc.stderr)

    def test_bad_port_exits_2_with_guidance(self) -> None:
        proc = self.run_cli("serve", str(self.html), "--port", "70000")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("65535", proc.stderr)

    def test_dry_run_quotes_a_space_in_the_file_name(self) -> None:
        spaced = self.html.with_name("guide page.html")
        spaced.write_text(HTML, encoding="utf-8")
        proc = self.run_cli(
            "serve",
            str(spaced),
            "--dry-run",
            "--port",
            "9",
            "--json",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["url"], "http://127.0.0.1:9/guide%20page.html")
        self.assertEqual(payload["file"], "guide page.html")

    def test_help_names_the_subcommand_and_flags(self) -> None:
        proc = self.run_cli("--help")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("serve", proc.stdout)
        self.assertIn("--json", proc.stdout)
        self.assertIn("--dry-run", proc.stdout)
        self.assertIn("--port", proc.stdout)


if __name__ == "__main__":
    unittest.main()
