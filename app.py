"""Local teaching server. All filtering happens before rendering the page."""
from datetime import date
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from string import Template
from urllib.parse import parse_qs, urlsplit

from model import read_events, review

TEMPLATE = Template(Path(__file__).with_name("desk.html").read_text())


def stamp(day):
    return date.fromisoformat(day).strftime("%d %b %Y")


def render(query):
    args = parse_qs(query, keep_blank_values=True)
    when = date.fromisoformat(args.get("date", ["2024-10-31"])[0])
    mode = args.get("mode", ["snapshot"])[0]
    if mode not in ("review", "snapshot"):
        raise ValueError("Invalid mode")
    retrospective = mode == "review"
    end = date.fromisoformat(args["end"][0]) if retrospective and "end" in args else max(date(2025, 4, 30), when)
    data = review(read_events(), when, end if retrospective else None)
    forecasts = data["forecasts"]
    actual = data.get("outcome")
    rows = []
    for f in reversed(forecasts):
        left = (float(f["low"]) - 1) * 25
        width = (float(f["high"]) - float(f["low"])) * 25
        marker = f'<i style="left:{(float(actual["actual"])-1)*25}%"></i>' if actual else ""
        rows.append(f"""
        <div class="row">
          <a href="{escape(f['source'])}" target="_blank" rel="noopener">{stamp(f['published'])} ↗</a>
          <div class="track"><b style="left:{left}%;width:{width}%"></b>{marker}</div>
          <span>{f['low']}–{f['high']}%</span>
        </div>""")
    if not forecasts:
        title, note = "No forecast on file", "Choose a later date. This case covers Infosys FY25."
    elif not retrospective:
        title = f"{forecasts[-1]['low']}–{forecasts[-1]['high']}%"
        note = "Latest forecast in this collection by the selected date. Switch to retrospective to compare an outcome."
    elif not actual:
        title, note = "Outcome unavailable", "No annual result in the collection by the selected results cutoff."
    else:
        title = data["verdict"] + " the range"
        delta = f" · {data['gap'].normalize():f} percentage points from the nearest boundary" if data["gap"] else ""
        note = f"""<a target="_blank" rel="noopener" href="{escape(actual['source'])}">Actual {actual['actual']}% · {stamp(actual['published'])} ↗</a>{delta}"""
    return TEMPLATE.substitute(
        when=when.isoformat(), end=end.isoformat(), title=title, note=note,
        rows="".join(rows), checked="selected" if retrospective else "",
        legend="Blue · forecast &nbsp; / &nbsp; Orange · actual" if actual else "Blue · forecast range",
        mode="Retrospective" if retrospective else "Forecast only",
    )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/":
            return self.send_error(404)
        try:
            body = render(url.query).encode()
        except ValueError:
            return self.send_error(400, "Use valid dates with results on or after the forecast cutoff.")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer((os.getenv("DESK_HOST", "127.0.0.1"), 8765), Handler) as server:
        print("Open http://127.0.0.1:8765", flush=True)
        server.serve_forever()
