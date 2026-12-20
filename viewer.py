#!/usr/bin/env python3
"""Lightweight LAN gallery + Markdown + interactive 3D GLB viewer for cdock."""
import html
import http.server
import os
import re
import socketserver
import urllib.parse
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT", "8765"))

BASE_CSS = """
  :root {
    --bg: #121210;
    --panel: #1d1c19;
    --border: #33312b;
    --text: #ece7dc;
    --muted: #9a9486;
    --accent: #1fa3a3;
    --accent2: #577a9e;
    --code-bg: #262520;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    background: var(--bg);
    color: var(--text);
    padding: 16px;
    line-height: 1.55;
  }
  header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    border-bottom: 1px solid var(--border);
    padding-bottom: 12px;
    margin-bottom: 18px;
  }
  h1.brand { margin: 0; font-size: 1.15rem; letter-spacing: 0.08em; text-transform: uppercase; }
  h1.brand span { color: var(--accent); }
  .actions { display: flex; gap: 8px; flex-wrap: wrap; }
  .btn {
    background: var(--panel);
    color: var(--text);
    border: 1px solid var(--border);
    padding: 6px 12px;
    border-radius: 6px;
    text-decoration: none;
    font-size: 0.85rem;
    cursor: pointer;
    font-family: inherit;
  }
  .btn:hover { border-color: var(--accent); color: var(--accent); }
  .btn-primary { border-color: var(--accent); color: var(--accent); }
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 16px;
  }
  .card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
  }
  .card-head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 8px;
    padding: 10px 12px;
    border-bottom: 1px solid var(--border);
  }
  .name { font-weight: 700; font-size: 0.9rem; word-break: break-all; }
  .meta { color: var(--muted); font-size: 0.75rem; white-space: nowrap; }
  .img-wrap { display: block; background: #f4f4f2; }
  .img-wrap img { display: block; width: 100%; height: auto; }
  .vid-wrap { display: block; background: #0f1215; }
  .vid-wrap video { display: block; width: 100%; height: auto; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; padding: 10px 12px; }
  .chip {
    font-size: 0.75rem;
    padding: 3px 8px;
    border-radius: 4px;
    border: 1px solid var(--border);
    color: var(--text);
    text-decoration: none;
  }
  .chip:hover { border-color: var(--accent); color: var(--accent); }
  .chip-3d { border-color: var(--accent); color: var(--accent); font-weight: 700; }
  .empty { color: var(--muted); }
  /* 3D GLB Viewer */
  .viewer-shell {
    max-width: 1100px;
    margin: 0 auto;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
  }
  model-viewer {
    width: 100%;
    height: 74vh;
    min-height: 420px;
    background: radial-gradient(circle at 50% 35%, #2b3036 0%, #141618 100%);
    --poster-color: transparent;
  }
  .viewer-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 10px 14px;
    border-top: 1px solid var(--border);
    font-size: 0.8rem;
    color: var(--muted);
  }
  /* Markdown document styling */
  .doc {
    max-width: 860px;
    margin: 0 auto;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 20px 24px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }
  .doc h1, .doc h2, .doc h3, .doc h4 {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    color: var(--text);
    margin-top: 1.4em;
    margin-bottom: 0.5em;
  }
  .doc h1 { font-size: 1.5rem; margin-top: 0; border-bottom: 1px solid var(--border); padding-bottom: 8px; }
  .doc h2 { font-size: 1.2rem; color: var(--accent); border-bottom: 1px solid var(--border); padding-bottom: 4px; }
  .doc h3 { font-size: 1.02rem; }
  .doc hr { border: none; border-top: 1px solid var(--border); margin: 20px 0; }
  .doc p { margin: 0.6em 0; }
  .doc ul, .doc ol { padding-left: 1.4em; margin: 0.5em 0; }
  .doc li { margin: 0.3em 0; }
  .doc code {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    background: var(--code-bg);
    padding: 2px 5px;
    border-radius: 4px;
    font-size: 0.88em;
    color: #9dd4e8;
  }
  .doc pre {
    background: var(--code-bg);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 12px;
    overflow-x: auto;
  }
  .doc pre code { background: none; padding: 0; color: var(--text); }
  .doc table {
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0;
    font-size: 0.9rem;
    display: block;
    overflow-x: auto;
  }
  .doc th, .doc td {
    border: 1px solid var(--border);
    padding: 7px 10px;
    text-align: left;
  }
  .doc th { background: var(--code-bg); color: var(--accent); }
  .doc a { color: var(--accent); }
  .doc input[type="checkbox"] { accent-color: var(--accent); margin-right: 6px; }
"""


def inline_md(text: str) -> str:
    s = html.escape(text)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    return s


def render_markdown(md_text: str) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    in_code = False
    code_lines = []
    list_tag = None

    def close_list():
        nonlocal list_tag
        if list_tag:
            out.append(f"</{list_tag}>")
            list_tag = None

    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            close_list()
            if not in_code:
                in_code = True
                code_lines = []
            else:
                in_code = False
                out.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
            i += 1
            continue
        if in_code:
            code_lines.append(line)
            i += 1
            continue

        stripped = line.strip()
        if not stripped:
            close_list()
            i += 1
            continue

        if re.match(r"^-{3,}$|^\*{3,}$", stripped):
            close_list()
            out.append("<hr />")
            i += 1
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            close_list()
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline_md(m.group(2))}</h{lvl}>")
            i += 1
            continue

        if "|" in stripped and i + 1 < len(lines) and re.match(r"^\|?[\s:-]+\|[\s|:-]+$", lines[i + 1].strip()):
            close_list()
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            out.append("<table><thead><tr>" + "".join(f"<th>{inline_md(h)}</th>" for h in headers) + "</tr></thead><tbody>")
            i += 2
            while i < len(lines) and "|" in lines[i].strip():
                row = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                out.append("<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in row) + "</tr>")
                i += 1
            out.append("</tbody></table>")
            continue

        m = re.match(r"^[-*]\s+(.*)$", stripped)
        if m:
            if list_tag != "ul":
                close_list()
                out.append("<ul>")
                list_tag = "ul"
            item = m.group(1)
            tm = re.match(r"^\[( |x|X)\]\s+(.*)$", item)
            if tm:
                checked = " checked" if tm.group(1).lower() == "x" else ""
                out.append(f'<li><input type="checkbox" disabled{checked} />{inline_md(tm.group(2))}</li>')
            else:
                out.append(f"<li>{inline_md(item)}</li>")
            i += 1
            continue

        m = re.match(r"^\d+\.\s+(.*)$", stripped)
        if m:
            if list_tag != "ol":
                close_list()
                out.append("<ol>")
                list_tag = "ol"
            out.append(f"<li>{inline_md(m.group(1))}</li>")
            i += 1
            continue

        close_list()
        out.append(f"<p>{inline_md(stripped)}</p>")
        i += 1

    close_list()
    if in_code:
        out.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
    return "\n".join(out)


def build_index() -> bytes:
    videos = sorted(
        [p for p in ROOT.iterdir() if p.is_file() and p.suffix.lower() in {".mp4", ".webm"}],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    images = sorted(
        [p for p in ROOT.iterdir() if p.is_file() and p.suffix.lower() in {".png", ".svg", ".jpg", ".jpeg", ".webp"}],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    glbs = sorted(
        [p for p in ROOT.iterdir() if p.is_file() and p.suffix.lower() == ".glb"],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    latest_glb_btn = ""
    if glbs:
        latest_glb_btn = f'<a class="btn btn-primary" href="/view3d/{urllib.parse.quote(glbs[0].name)}">3D: {html.escape(glbs[0].stem)}</a>'

    cards = []
    for vid in videos:
        mtime = int(vid.stat().st_mtime)
        ts = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
        url = f"/{urllib.parse.quote(vid.name)}?t={mtime}"
        size_mb = vid.stat().st_size / (1024 * 1024)
        cards.append(f"""
        <article class="card">
          <div class="card-head">
            <span class="name">{html.escape(vid.name)}</span>
            <span class="meta">{ts} · {size_mb:.1f} MB</span>
          </div>
          <div class="vid-wrap">
            <video src="{url}" controls loop playsinline muted preload="metadata"></video>
          </div>
          <div class="chips">
            <a class="chip chip-3d" href="{url}" target="_blank">OPEN MP4</a>
            <a class="chip" href="{url}" download>DOWNLOAD</a>
          </div>
        </article>
        """)
    for img in images:
        stem = img.stem
        base_stem = stem[:-4] if stem.endswith("_iso") else stem
        mtime = int(img.stat().st_mtime)
        ts = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
        url = f"/{urllib.parse.quote(img.name)}?t={mtime}"
        extras = []
        glb_cand = ROOT / f"{base_stem}.glb"
        if glb_cand.exists():
            extras.append(f'<a class="chip chip-3d" href="/view3d/{urllib.parse.quote(glb_cand.name)}">3D VIEW</a>')
        for ext in (".sculta", ".stl", ".glb", ".step", ".3mf", ".svg"):
            cand = ROOT / f"{base_stem}{ext}"
            if cand.exists() and cand.name != img.name:
                extras.append(f'<a class="chip" href="/{urllib.parse.quote(cand.name)}">{ext.lstrip(".").upper()}</a>')
        cards.append(f"""
        <article class="card">
          <div class="card-head">
            <span class="name">{html.escape(img.name)}</span>
            <span class="meta">{ts}</span>
          </div>
          <a href="{url}" target="_blank" class="img-wrap">
            <img src="{url}" alt="{html.escape(img.name)}" loading="lazy" />
          </a>
          <div class="chips">{"".join(extras)}</div>
        </article>
        """)

    if not cards:
        cards.append('<p class="empty">No renders yet in /home/runvnc/cdock.</p>')

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>cdock // render viewer</title>
<style>{BASE_CSS}</style>
</head>
<body>
  <header>
    <h1 class="brand"><span>cdock</span> // render viewer</h1>
    <div class="actions">
      {latest_glb_btn}
      <a class="btn" href="/DESIGN_RISCV.md">DESIGN_RISCV.md</a>
      <a class="btn" href="/DESIGN.md">DESIGN.md</a>
      <button class="btn" onclick="location.reload()">Refresh</button>
    </div>
  </header>
  <main class="grid">
    {"".join(cards)}
  </main>
</body>
</html>"""
    return page.encode("utf-8")


def build_markdown_page(path: Path) -> bytes:
    md_html = render_markdown(path.read_text(encoding="utf-8", errors="replace"))
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>cdock // {html.escape(path.name)}</title>
<style>{BASE_CSS}</style>
</head>
<body>
  <header>
    <h1 class="brand"><span>cdock</span> // {html.escape(path.name)}</h1>
    <div class="actions">
      <a class="btn" href="/">← Gallery</a>
      <a class="btn" href="/{urllib.parse.quote(path.name)}?raw=1">Raw</a>
      <button class="btn" onclick="location.reload()">Refresh</button>
    </div>
  </header>
  <article class="doc">
    {md_html}
  </article>
</body>
</html>"""
    return page.encode("utf-8")


def build_glb_viewer_page(path: Path) -> bytes:
    mtime = int(path.stat().st_mtime)
    glb_url = f"/{urllib.parse.quote(path.name)}?t={mtime}"
    glbs = sorted(
        [p for p in ROOT.iterdir() if p.is_file() and p.suffix.lower() == ".glb"],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    switcher = "".join(
        f'<a class="chip{" chip-3d" if g.name == path.name else ""}" href="/view3d/{urllib.parse.quote(g.name)}">{html.escape(g.stem)}</a>'
        for g in glbs
    )
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>cdock 3D // {html.escape(path.name)}</title>
<script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/3.5.0/model-viewer.min.js"></script>
<style>{BASE_CSS}</style>
</head>
<body>
  <header>
    <h1 class="brand"><span>cdock 3D</span> // {html.escape(path.stem)}</h1>
    <div class="actions">
      <a class="btn" href="/">← Gallery</a>
      <a class="btn" href="{glb_url}" download>Download GLB</a>
      <a class="btn" href="/DESIGN_RISCV.md">DESIGN_RISCV.md</a>
      <a class="btn" href="/DESIGN.md">DESIGN.md</a>
    </div>
  </header>
  <div class="viewer-shell">
    <model-viewer
      id="mv"
      src="{glb_url}"
      camera-controls
      touch-action="pan-y"
      shadow-intensity="0.8"
      exposure="1.05"
      environment-image="neutral"
      camera-orbit="35deg 68deg 115%"
      min-camera-orbit="auto auto 40%"
      max-camera-orbit="auto auto 300%"
    ></model-viewer>
    <div class="viewer-bar">
      <span>Drag to orbit · Pinch/scroll to zoom · Two-finger drag to pan</span>
      <div class="chips" style="padding:0">{switcher}</div>
    </div>
  </div>
</body>
</html>"""
    return page.encode("utf-8")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        if parsed.path in ("/", "/index.html"):
            body = build_index()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path.startswith("/view3d/"):
            rel = urllib.parse.unquote(parsed.path[len("/view3d/"):])
            target = (ROOT / rel).resolve()
            if target.is_file() and target.suffix.lower() == ".glb" and ROOT in target.parents:
                body = build_glb_viewer_page(target)
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
                return
        if parsed.path.lower().endswith(".md") and "raw" not in qs:
            rel = urllib.parse.unquote(parsed.path.lstrip("/"))
            target = (ROOT / rel).resolve()
            if target.is_file() and ROOT in target.parents:
                body = build_markdown_page(target)
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
                return
        super().do_GET()


class ThreadingTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True


if __name__ == "__main__":
    with ThreadingTCPServer(("0.0.0.0", PORT), Handler) as httpd:
        print(f"Serving cdock renders on http://0.0.0.0:{PORT}", flush=True)
        httpd.serve_forever()
