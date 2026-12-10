"""Build site/api/_data/site_guide.md: what each page of the site says and shows, for the chat.

Renders the built site in a headless browser and records, in page order, every section's
heading, its text, and each chart's title, subtitle, axis titles, legend and labels.

Needs: `npm run build` in site/, and `pip install playwright` (uses system Chrome).
Usage: python scripts/build_site_guide.py
"""
import functools, http.server, os, re, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "site", "dist")
OUT = os.path.join(ROOT, "site", "api", "_data", "site_guide.md")
PAGES = [("/", "Home"), ("/findings", "Findings"), ("/methodology", "Methodology"), ("/sources", "Sources")]
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")

EXTRACT = r"""() => {
  const out = [], seen = new Set(), clean = s => (s || '').replace(/\s+/g, ' ').trim();
  const push = s => { s = clean(s); if (s && !seen.has(s)) { seen.add(s); out.push(s); } };
  const walk = root => {
    for (const n of root.querySelectorAll('h1,h2,h3,.kicker,.statement,.display-line,p,li,.table-row,.chart-block,.chart')) {
      if (n.closest('nav,header,footer,.footer,.jump-nav,.f-jump')) continue;
      if (!n.matches('.chart') && n.closest('.chart, .chart-wrap')) continue;   // chart titles go in the [CHART] line
      if (n.matches('.chart')) {
        const blk = n.closest('.chart-wrap') || n.parentElement;
        const t = clean(blk.querySelector('.chart-title, h3, h4')?.textContent);
        const sub = clean(blk.querySelector('.chart-sub, .mono')?.textContent);
        const axes = [...n.querySelectorAll('text.axis-title')].map(x => clean(x.textContent));
        const labels = [...n.querySelectorAll('svg text:not(.axis-title)')].map(x => clean(x.textContent)).filter(x => x && !/^[−\-+]?[\d.,]+%?$/.test(x));
        const legend = [...blk.querySelectorAll('.legend span, .legend li, .chart-legend span')].map(x => clean(x.textContent)).filter(Boolean);
        push(`[CHART] "${t}"${sub ? ' (' + sub + ')' : ''} | axis titles: ${axes.join(' / ') || 'none'}` +
             (legend.length ? ` | legend: ${[...new Set(legend)].join(', ')}` : '') +
             (labels.length ? ` | labels: ${[...new Set(labels)].slice(0, 30).join(', ')}` : ''));
        continue;
      }
      if (n.matches('li') && n.querySelector('p')) continue;
      if (n.matches('.table-row')) { push('[ROW] ' + [...n.children].map(c => clean(c.textContent)).join(' | ')); continue; }
      const tag = n.matches('h1,.statement,.display-line') ? '# ' : n.matches('h2,h3') ? '## ' : n.matches('.kicker') ? '[SECTION] ' : n.matches('li') ? '- ' : '';
      push(tag + n.textContent);
    }
  };
  walk(document.querySelector('main') || document.body);
  return out;
}"""


def main():
    if not os.path.isdir(DIST):
        sys.exit("Build the site first: cd site && npm run build")

    class H(http.server.SimpleHTTPRequestHandler):
        def send_head(self):
            if "." not in os.path.basename(self.path.split("?")[0]):
                self.path = "/index.html"
            return super().send_head()
        def log_message(self, *a): pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=DIST))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    parts = ["# SleepGap site guide (what each page says and shows; generated from the built site)\n"]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
        for path, name in PAGES:
            pg.goto(base + path, wait_until="networkidle")
            for _ in range(40):                       # scroll so lazy charts draw
                pg.mouse.wheel(0, 900); pg.wait_for_timeout(60)
            pg.wait_for_timeout(500)
            lines = pg.evaluate(EXTRACT)
            parts.append(f"\n=== PAGE: {name} (sleepgap.vercel.app{path}) ===")
            parts += lines
        b.close()
    srv.shutdown()
    text = re.sub(r"<[^>]*>", "", "\n".join(parts))   # no markup from third-party bill titles
    open(OUT, "w").write(text + "\n")
    print(f"wrote {OUT}: {sum(len(x) for x in parts):,} chars")


if __name__ == "__main__":
    main()
