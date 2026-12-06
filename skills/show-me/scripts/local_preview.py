#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import NoReturn
from urllib.parse import quote

HOST = "127.0.0.1"


@dataclass(frozen=True)
class Preview:
    file_name: str
    root: Path
    host: str
    port: int | None
    dry_run: bool

    def url(self) -> str | None:
        if self.port is None:
            return None
        return f"http://{self.host}:{self.port}/{quote(self.file_name)}"

    def as_dict(self) -> dict[str, object]:
        return {
            "dry_run": self.dry_run,
            "file": self.file_name,
            "host": self.host,
            "port": self.port,
            "root": str(self.root),
            "url": self.url(),
        }


class PreviewServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def fail(message: str, code: int) -> NoReturn:
    print(message, file=sys.stderr)
    raise SystemExit(code)


def require_file(raw: str) -> Path:
    path = Path(raw)
    if not path.exists():
        fail(
            "Pass the path of an existing HTML file. "
            "Example: local_preview.py serve ./page.html",
            2,
        )
    if not path.is_file():
        fail(
            "Pass the path of the HTML file itself. A directory has no page URL. "
            "Example: local_preview.py serve ./page.html",
            2,
        )
    return path.resolve()


def require_port(port: int | None) -> int | None:
    if port is None:
        return None
    if port < 0 or port > 65535:
        fail(
            "Pass --port as an integer from 0 to 65535, "
            "or omit --port for an ephemeral port.",
            2,
        )
    return port


def preview_for(path: Path, port: int | None, dry_run: bool) -> Preview:
    return Preview(
        file_name=path.name,
        root=path.parent,
        host=HOST,
        port=port,
        dry_run=dry_run,
    )


def handler_for(root: Path) -> type[SimpleHTTPRequestHandler]:
    directory = str(root)

    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs) -> None:
            super().__init__(*args, directory=directory, **kwargs)

        def log_message(self, *_args) -> None:
            return None

    return Handler


def emit(preview: Preview, as_json: bool) -> None:
    if as_json:
        print(json.dumps(preview.as_dict(), sort_keys=True), flush=True)
        return
    url = preview.url()
    if url is not None:
        print(url, flush=True)
        return
    print(
        f"dry-run: would serve {preview.file_name} from {preview.root} on {preview.host}",
        flush=True,
    )


def bind_port(port: int | None) -> int:
    if port in (None, 0):
        return 0
    return port


def shown_port(port: int | None) -> int | None:
    if port in (None, 0):
        return None
    return port


def serve(path: Path, port: int | None, dry_run: bool, as_json: bool) -> int:
    if dry_run:
        emit(preview_for(path, shown_port(port), dry_run=True), as_json)
        return 0
    try:
        server = PreviewServer((HOST, bind_port(port)), handler_for(path.parent))
    except OSError:
        fail(
            "Could not bind 127.0.0.1. Omit --port to use an ephemeral port.",
            1,
        )
    bound = preview_for(path, int(server.server_address[1]), dry_run=False)
    emit(bound, as_json)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        return 0
    finally:
        server.server_close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="local_preview.py",
        description=(
            "Serve an HTML file from its parent directory on 127.0.0.1 "
            "and print a URL that loads sibling CSS and JavaScript."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Subcommands:\n"
            "  serve PATH    Bind 127.0.0.1 and print the page URL.\n"
            "\n"
            "Flags:\n"
            "  --json        Print one JSON object instead of a plain URL.\n"
            "  --dry-run     Resolve the file and print the plan without binding.\n"
            "  --port N      Bind this port. Omit it to let the OS choose.\n"
        ),
    )
    commands = parser.add_subparsers(dest="command", required=True)
    serve_cmd = commands.add_parser(
        "serve",
        help="Serve PATH from its parent directory and print the page URL.",
    )
    serve_cmd.add_argument("path", help="HTML file to publish.")
    serve_cmd.add_argument(
        "--port",
        type=int,
        default=None,
        help="Port on 127.0.0.1. Omit it, or pass 0, for an ephemeral port.",
    )
    serve_cmd.add_argument(
        "--json",
        action="store_true",
        help="Print one JSON object with url, port, root, and file.",
    )
    serve_cmd.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the plan without binding a port.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path = require_file(args.path)
    port = require_port(args.port)
    return serve(path, port, args.dry_run, args.json)


if __name__ == "__main__":
    sys.exit(main())
