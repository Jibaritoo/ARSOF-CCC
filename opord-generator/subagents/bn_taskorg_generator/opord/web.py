"""Slice 9 -- a page on this computer: choose an order, get a zip back."""

from __future__ import annotations

import html
import io
import tempfile
import zipfile
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from taskorg.ingestion.extractor import extract_bn_order
from taskorg.ingestion.loader import SUPPORTED_SUFFIXES, load_order_pages
from taskorg.generation.personalize import UnknownCompanyError, generate_company_task_org_for

from .package import build_package

_MAX_BYTES = 80 * 1024 * 1024

_PAGE = """<!doctype html><meta charset="utf-8"><title>OPORD Generator</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{font-family:system-ui,sans-serif;max-width:34rem;margin:2rem auto;padding:0 1rem}
label{display:block;margin:1rem 0 .3rem;font-weight:600}input,button{font-size:1rem;width:100%;box-sizing:border-box;padding:.5rem}
button{margin-top:1.5rem}</style>
<h1>OPORD Generator</h1>
<p>Everything it produces is a draft. Your order stays on this computer.</p>
<form method="post" action="/build" enctype="multipart/form-data">
<label>Battalion order (.pdf, .txt or .md)</label><input type="file" name="order" required>
<label>Your company, as the order writes it (for example A/4-23)</label><input name="company" required>
<label>Task organization transcription (optional .txt)</label><input type="file" name="taskorg">
<button>Build my drafts</button></form>"""


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, status, kind, body, extra=()):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        for name, value in extra:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def _fail(self, message):
        body = f"<meta charset='utf-8'><p>{html.escape(message)}</p><a href='/'>Back</a>"
        self._send(400, "text/html; charset=utf-8", body.encode())

    def _local(self) -> bool:
        """Refuse requests another website could send through the browser."""
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        origin = self.headers.get("Origin")
        return host in ("127.0.0.1", "localhost") and (
            not origin or origin == f"http://{self.headers.get('Host')}")

    def do_GET(self):
        if not self._local():
            return self._fail("Open this page at 127.0.0.1.")
        self._send(200, "text/html; charset=utf-8", _PAGE.encode())

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not self._local() or self.path != "/build" or not 0 < length <= _MAX_BYTES:
            return self._fail("That request cannot be used. Files must be under 80 MB.")
        head = f"Content-Type: {self.headers.get('Content-Type')}\r\n\r\n".encode()
        message = BytesParser(policy=policy.HTTP).parsebytes(head + self.rfile.read(length))
        fields = {p.get_param("name", header="content-disposition"): p for p in message.iter_parts()}
        order, company = fields.get("order"), fields.get("company")
        company = company.get_payload(decode=True).decode().strip() if company else ""
        suffix = Path(order.get_filename() or "").suffix.lower() if order else ""
        if not company or suffix not in SUPPORTED_SUFFIXES:
            return self._fail("Choose a .pdf, .txt or .md order and type your company.")
        try:
            with tempfile.TemporaryDirectory() as tmp:
                tmp = Path(tmp)
                path = tmp / f"order{suffix}"
                path.write_bytes(order.get_payload(decode=True))
                task_org = self._task_org(fields.get("taskorg"), path, company)
                package = build_package(path, company, tmp / "out", task_org)
                buffer = io.BytesIO()
                with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
                    for name in package.written:
                        archive.write(tmp / "out" / name, name)
        except Exception as error:  # shown to the one local user
            return self._fail(f"Could not build from that order: {error}")
        self._send(200, "application/zip", buffer.getvalue(),
                   [("Content-Disposition", 'attachment; filename="opord_drafts.zip"')])

    @staticmethod
    def _task_org(part, order_path, company):
        if part is not None and part.get_filename():
            text = part.get_payload(decode=True).decode("utf-8")
        else:
            pages = load_order_pages(str(order_path))
            text = "\n".join(pages[n] for n in sorted(pages))
        bn = extract_bn_order(text)
        if not bn.organic_units:
            return None
        try:
            return generate_company_task_org_for(bn, company)
        except UnknownCompanyError:
            # The task org file may write the company with its branch, e.g. "A/4-23 IN".
            match = [u.name for u in bn.organic_units if u.name.startswith(company + " ")]
            if not match:
                raise
            return generate_company_task_org_for(bn, match[0])


def make_server(port: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), _Handler)
