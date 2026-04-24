#!/usr/bin/env python3
"""
One-Pager Renderer — 90s Print Magazine Style
Usage: python3 render.py <input.json> [output.html]
"""

import json, sys, os
from pathlib import Path

ACCENT_COLORS = {
    "cyan":   "#00b8b0",
    "amber":  "#e8a020",
    "green":  "#2ec84a",
    "purple": "#9050f0",
    "red":    "#d04040",
    "blue":   "#4090e8",
    "yellow": "#d8b800",
    "teal":   "#20c890",
}

def accent(key):
    return ACCENT_COLORS.get(key, "#888")

def render_toc(toc):
    items = ""
    for item in toc:
        items += f"""
        <div class="toc-item">
          <span class="toc-num">{item['num']}</span>
          <span class="toc-title">{item['title']}</span>
        </div>"""
    return f'<nav class="toc">{items}</nav>'

def render_section_compare(s):
    cols = ""
    for col in s["columns"]:
        c = accent(col["accent"])
        items_html = "".join(f'<li>{it}</li>' for it in col["items"])
        tag = f'<span class="col-tag" style="border-color:{c};color:{c}">{col["tag"]}</span>' if col.get("tag") else ""
        cols += f"""
        <div class="compare-col" style="--accent:{c}">
          <div class="col-header">
            <span class="col-label">{col['label']}</span>{tag}
          </div>
          <ul class="col-items">{items_html}</ul>
        </div>"""
    return f"""
    <div class="section-lead">{s['lead']}</div>
    <div class="compare-grid">{cols}</div>"""

def render_section_grid(s):
    cards = ""
    for item in s["items"]:
        c = accent(item["accent"])
        cmds_html = "".join(f'<span class="cmd">{cmd}</span>' for cmd in item["cmds"])
        cards += f"""
        <div class="cmd-card" style="--accent:{c}">
          <div class="cmd-card-label">{item['label']}</div>
          <div class="cmd-card-cmds">{cmds_html}</div>
        </div>"""
    return f"""
    <div class="section-lead">{s['lead']}</div>
    <div class="cmd-grid">{cards}</div>"""

def render_section_trio(s):
    items_html = ""
    for item in s["items"]:
        c = accent(item["accent"])
        example = item["example"].replace("\n", "<br>")
        items_html += f"""
        <div class="trio-item" style="--accent:{c}">
          <div class="trio-label" style="color:{c}">{item['label']}</div>
          <div class="trio-example"><code>{example}</code></div>
          <div class="trio-desc">{item['desc']}</div>
        </div>"""
    return f"""
    <div class="section-lead">{s['lead']}</div>
    <div class="trio-grid">{items_html}</div>"""

def render_section_split(s):
    lc = accent(s["left"]["accent"])
    rc = accent(s["right"]["accent"])
    code_lines = "".join(f'<div class="code-line">{l}</div>' for l in s["left"]["code"])
    return f"""
    <div class="section-lead">{s['lead']}</div>
    <div class="split-grid">
      <div class="split-panel" style="--accent:{lc}">
        <div class="split-label" style="color:{lc}">{s['left']['label']}</div>
        <div class="code-block">{code_lines}</div>
      </div>
      <div class="split-panel" style="--accent:{rc}">
        <div class="split-label" style="color:{rc}">{s['right']['label']}</div>
        <div class="dashboard-cmd">{s['right']['command']}</div>
        <div class="dashboard-desc">{s['right']['desc']}</div>
        <div class="dashboard-tiles">
          {''.join(f'<div class="tile" style="border-color:{rc}"><span>session-{i+1}</span></div>' for i in range(4))}
        </div>
      </div>
    </div>"""

def render_section_flow(s):
    steps_html = ""
    for i, step in enumerate(s["steps"]):
        c = accent(step["accent"])
        sub_lines = step["sub"].replace("\n","<br>")
        desc_lines = step["desc"].replace("\n","<br>")
        arrow = '<div class="flow-arrow">→</div>' if i < len(s["steps"])-1 else ""
        steps_html += f"""
        <div class="flow-step" style="--accent:{c}">
          <div class="flow-num" style="color:{c}">{step['num']}</div>
          <div class="flow-title">{step['title']}</div>
          <div class="flow-sub">{sub_lines}</div>
          <div class="flow-desc" style="color:{c}">{desc_lines}</div>
        </div>{arrow}"""
    return f"""
    <div class="section-lead">{s['lead']}</div>
    <div class="flow-track">{steps_html}</div>"""

SECTION_RENDERERS = {
    "compare": render_section_compare,
    "grid":    render_section_grid,
    "trio":    render_section_trio,
    "split":   render_section_split,
    "flow":    render_section_flow,
}

def render_section(s):
    body = SECTION_RENDERERS.get(s["type"], lambda s: "")(s)
    return f"""
    <section class="mag-section" id="{s['id']}">
      <div class="section-eyebrow">{s['num']}</div>
      <h2 class="section-heading">{s['heading']}</h2>
      {body}
    </section>"""

def render(data):
    meta = data["meta"]
    toc_html = render_toc(data["toc"])
    sections_html = "\n".join(render_section(s) for s in data["sections"])

    return f"""<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{meta['title']}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;0,900;1,400;1,700&family=IBM+Plex+Mono:wght@300;400;500&family=IBM+Plex+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>
/* ── Reset & Base ─────────────────────────────────── */
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

:root {{
  --paper:   #f5f0e8;
  --paper2:  #ede8dc;
  --ink:     #1a1510;
  --ink2:    #4a4035;
  --ink3:    #8a7a68;
  --rule:    #c8b898;
  --cyan:    #00b8b0;
  --amber:   #e8a020;
  --serif:   'Playfair Display', Georgia, serif;
  --mono:    'IBM Plex Mono', 'Courier New', monospace;
  --sans:    'IBM Plex Sans', Arial, sans-serif;
}}

html {{ font-size: 16px; }}

body {{
  background: var(--paper);
  color: var(--ink);
  font-family: var(--mono);
  line-height: 1.6;
  /* paper texture via CSS noise */
  background-image:
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='300'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='300' height='300' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E");
  background-repeat: repeat;
  min-height: 100vh;
}}

/* ── Sepia / film overlay ─────────────────────────── */
body::before {{
  content: '';
  position: fixed;
  inset: 0;
  background: rgba(160, 120, 60, 0.06);
  pointer-events: none;
  z-index: 9999;
  mix-blend-mode: multiply;
}}

/* ── Masthead ─────────────────────────────────────── */
.masthead {{
  border-bottom: 3px double var(--ink);
  padding: 2rem 3rem 1.2rem;
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: end;
  gap: 1rem;
  background: var(--paper2);
  position: relative;
  overflow: hidden;
}}

.masthead-left {{ }}

.issue-line {{
  font-family: var(--mono);
  font-size: 0.7rem;
  letter-spacing: 0.2em;
  color: var(--ink3);
  text-transform: uppercase;
  margin-bottom: 0.4rem;
}}

.mag-title {{
  font-family: var(--serif);
  font-size: clamp(3.5rem, 8vw, 7rem);
  font-weight: 900;
  line-height: 0.9;
  letter-spacing: -0.02em;
  /* overflow bleed — key 90s effect */
  margin-left: -0.04em;
  color: var(--ink);
  position: relative;
}}

.mag-title::after {{
  content: attr(data-title);
  position: absolute;
  left: 0; top: 0;
  color: transparent;
  -webkit-text-stroke: 1px var(--ink3);
  opacity: 0.15;
  transform: translate(4px, 4px);
  z-index: -1;
}}

.mag-subtitle {{
  font-family: var(--sans);
  font-size: 0.85rem;
  font-weight: 300;
  color: var(--ink2);
  margin-top: 0.6rem;
  letter-spacing: 0.05em;
}}

.masthead-right {{
  text-align: right;
}}

.masthead-meta {{
  font-family: var(--mono);
  font-size: 0.65rem;
  color: var(--ink3);
  line-height: 1.8;
  letter-spacing: 0.1em;
}}

.masthead-rule {{
  grid-column: 1 / -1;
  height: 1px;
  background: var(--rule);
  margin-top: 1rem;
}}

/* ── TOC ──────────────────────────────────────────── */
.toc {{
  padding: 1.2rem 3rem;
  border-bottom: 1px solid var(--rule);
  display: flex;
  gap: 0;
  background: var(--paper);
  flex-wrap: wrap;
}}

.toc-item {{
  display: flex;
  align-items: baseline;
  gap: 0.4rem;
  padding: 0.4rem 1.6rem 0.4rem 0;
  cursor: pointer;
  border-right: 1px solid var(--rule);
  margin-right: 1.6rem;
  transition: all 0.2s;
}}

.toc-item:last-child {{
  border-right: none;
}}

.toc-item:hover .toc-num {{
  font-size: 1.4rem;
  color: var(--ink);
}}

.toc-num {{
  font-family: var(--serif);
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--ink3);
  transition: all 0.2s;
  line-height: 1;
}}

.toc-title {{
  font-family: var(--mono);
  font-size: 0.72rem;
  letter-spacing: 0.08em;
  color: var(--ink2);
  text-transform: uppercase;
}}

/* ── Main layout ──────────────────────────────────── */
.mag-body {{
  max-width: 1400px;
  margin: 0 auto;
  padding: 3rem 3rem 0;
}}

/* ── Section base ─────────────────────────────────── */
.mag-section {{
  margin-bottom: 4rem;
  padding-bottom: 3rem;
  border-bottom: 1px solid var(--rule);
  position: relative;
}}

.section-eyebrow {{
  font-family: var(--serif);
  font-size: 5rem;
  font-weight: 900;
  color: var(--rule);
  line-height: 1;
  position: absolute;
  top: -1.2rem;
  right: 0;
  user-select: none;
  letter-spacing: -0.04em;
}}

.section-heading {{
  font-family: var(--serif);
  font-size: clamp(2rem, 4vw, 3.2rem);
  font-weight: 700;
  font-style: italic;
  line-height: 1.1;
  margin-bottom: 1.2rem;
  color: var(--ink);
  /* bleed left */
  margin-left: -0.04em;
}}

.section-lead {{
  font-family: var(--sans);
  font-size: 0.9rem;
  color: var(--ink2);
  font-weight: 300;
  max-width: 60ch;
  margin-bottom: 2rem;
  line-height: 1.7;
  border-left: 2px solid var(--rule);
  padding-left: 1rem;
}}

/* ── Compare ──────────────────────────────────────── */
.compare-grid {{
  display: grid;
  grid-template-columns: 3fr 2fr;
  gap: 2px;
}}

.compare-col {{
  border: 1px solid color-mix(in srgb, var(--accent) 40%, var(--rule));
  padding: 1.4rem;
  background: color-mix(in srgb, var(--accent) 4%, var(--paper));
}}

.col-header {{
  display: flex;
  align-items: center;
  gap: 0.8rem;
  margin-bottom: 1rem;
  padding-bottom: 0.6rem;
  border-bottom: 1px solid color-mix(in srgb, var(--accent) 30%, var(--rule));
}}

.col-label {{
  font-family: var(--mono);
  font-size: 0.75rem;
  font-weight: 500;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  color: var(--accent);
}}

.col-tag {{
  font-family: var(--mono);
  font-size: 0.6rem;
  letter-spacing: 0.1em;
  padding: 2px 8px;
  border: 1px solid;
  opacity: 0.8;
}}

.col-items {{
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}}

.col-items li {{
  font-family: var(--mono);
  font-size: 0.78rem;
  color: var(--ink2);
  padding-left: 1.2em;
  position: relative;
}}

.col-items li::before {{
  content: '›';
  position: absolute;
  left: 0;
  color: var(--accent);
  font-weight: bold;
}}

/* ── Command Grid ─────────────────────────────────── */
.cmd-grid {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 2px;
}}

.cmd-card {{
  border: 1px solid color-mix(in srgb, var(--accent) 35%, var(--rule));
  background: color-mix(in srgb, var(--accent) 4%, var(--paper));
  padding: 1rem;
}}

.cmd-card-label {{
  font-family: var(--mono);
  font-size: 0.68rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--accent);
  margin-bottom: 0.8rem;
  padding-bottom: 0.4rem;
  border-bottom: 1px solid color-mix(in srgb, var(--accent) 25%, var(--rule));
}}

.cmd-card-cmds {{
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
}}

.cmd {{
  font-family: var(--mono);
  font-size: 0.72rem;
  color: var(--ink2);
}}

.cmd::before {{
  content: '$ ';
  color: var(--ink3);
}}

/* ── Trio ─────────────────────────────────────────── */
.trio-grid {{
  display: grid;
  grid-template-columns: 1fr 1.4fr 1.2fr;
  gap: 2px;
}}

.trio-item {{
  border: 1px solid color-mix(in srgb, var(--accent) 35%, var(--rule));
  background: color-mix(in srgb, var(--accent) 4%, var(--paper));
  padding: 1.4rem;
}}

.trio-label {{
  font-family: var(--mono);
  font-size: 0.72rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  margin-bottom: 0.8rem;
  font-weight: 500;
}}

.trio-example {{
  background: rgba(0,0,0,0.06);
  padding: 0.6rem 0.8rem;
  margin-bottom: 0.8rem;
  border-left: 2px solid var(--accent);
}}

.trio-example code {{
  font-family: var(--mono);
  font-size: 0.75rem;
  color: var(--ink);
}}

.trio-desc {{
  font-family: var(--sans);
  font-size: 0.76rem;
  color: var(--ink3);
  line-height: 1.5;
  font-weight: 300;
}}

/* ── Split ────────────────────────────────────────── */
.split-grid {{
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 2px;
}}

.split-panel {{
  border: 1px solid color-mix(in srgb, var(--accent) 35%, var(--rule));
  background: color-mix(in srgb, var(--accent) 4%, var(--paper));
  padding: 1.4rem;
}}

.split-label {{
  font-family: var(--mono);
  font-size: 0.72rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  font-weight: 500;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid color-mix(in srgb, var(--accent) 25%, var(--rule));
}}

.code-block {{
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}}

.code-line {{
  font-family: var(--mono);
  font-size: 0.74rem;
  color: var(--ink2);
  padding: 0.2rem 0;
}}

.code-line::before {{
  content: '> ';
  color: var(--ink3);
}}

.dashboard-cmd {{
  font-family: var(--mono);
  font-size: 1rem;
  font-weight: 500;
  color: var(--accent);
  margin-bottom: 0.6rem;
}}

.dashboard-desc {{
  font-family: var(--sans);
  font-size: 0.8rem;
  color: var(--ink2);
  font-weight: 300;
  line-height: 1.6;
  margin-bottom: 1.2rem;
}}

.dashboard-tiles {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4px;
}}

.tile {{
  border: 1px solid;
  padding: 0.4rem 0.6rem;
  font-family: var(--mono);
  font-size: 0.62rem;
  color: var(--ink3);
  background: rgba(0,0,0,0.04);
  opacity: 0.7;
}}

/* ── Flow ─────────────────────────────────────────── */
.flow-track {{
  display: flex;
  align-items: stretch;
  gap: 0;
}}

.flow-step {{
  flex: 1;
  border: 1px solid color-mix(in srgb, var(--accent) 35%, var(--rule));
  background: color-mix(in srgb, var(--accent) 4%, var(--paper));
  padding: 1.4rem;
  position: relative;
}}

.flow-step::before {{
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 3px;
  background: var(--accent);
}}

.flow-num {{
  font-family: var(--serif);
  font-size: 2.5rem;
  font-weight: 900;
  line-height: 1;
  margin-bottom: 0.4rem;
  opacity: 0.8;
}}

.flow-title {{
  font-family: var(--serif);
  font-size: 1.1rem;
  font-weight: 700;
  margin-bottom: 0.5rem;
  color: var(--ink);
}}

.flow-sub {{
  font-family: var(--mono);
  font-size: 0.7rem;
  color: var(--ink3);
  margin-bottom: 0.6rem;
  line-height: 1.5;
}}

.flow-desc {{
  font-family: var(--mono);
  font-size: 0.72rem;
  font-weight: 500;
  line-height: 1.5;
}}

.flow-arrow {{
  display: flex;
  align-items: center;
  padding: 0 0.4rem;
  font-size: 1.4rem;
  color: var(--ink3);
  flex-shrink: 0;
}}

/* ── Footer ───────────────────────────────────────── */
.mag-footer {{
  border-top: 3px double var(--ink);
  margin-top: 2rem;
  padding: 1.4rem 3rem;
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  align-items: center;
  background: var(--paper2);
  font-family: var(--mono);
  font-size: 0.65rem;
  color: var(--ink3);
  letter-spacing: 0.08em;
}}

.footer-center {{
  text-align: center;
}}

.footer-right {{
  text-align: right;
}}

.footer-rule {{
  grid-column: 1 / -1;
  height: 1px;
  background: var(--rule);
  margin-bottom: 1rem;
}}

/* ── Scrollbar ────────────────────────────────────── */
::-webkit-scrollbar {{ width: 6px; }}
::-webkit-scrollbar-track {{ background: var(--paper2); }}
::-webkit-scrollbar-thumb {{ background: var(--rule); }}

/* ── Page scroll progress bar ─────────────────────── */
#progress-bar {{
  position: fixed;
  top: 0; left: 0;
  height: 3px;
  background: var(--amber);
  width: 0%;
  z-index: 10000;
  transition: width 0.1s;
}}

/* ── TOC smooth scroll indicator ─────────────────── */
.toc-item.active .toc-num {{
  color: var(--ink);
  font-size: 1.1rem;
}}

/* ── Responsive ───────────────────────────────────── */
@media (max-width: 900px) {{
  .cmd-grid {{ grid-template-columns: repeat(2, 1fr); }}
  .compare-grid, .trio-grid, .split-grid {{ grid-template-columns: 1fr; }}
  .flow-track {{ flex-direction: column; }}
  .flow-arrow {{ transform: rotate(90deg); align-self: center; }}
  .mag-title {{ font-size: 3rem; }}
  .masthead {{ padding: 1.2rem 1.2rem 1rem; }}
  .mag-body {{ padding: 1.5rem 1.2rem 0; }}
  .toc {{ padding: 0.8rem 1.2rem; }}
}}
</style>
</head>
<body>

<div id="progress-bar"></div>

<!-- Masthead -->
<header class="masthead">
  <div class="masthead-left">
    <div class="issue-line">{meta['label']} &nbsp;/&nbsp; {meta['issue']} &nbsp;/&nbsp; {meta['topic']}</div>
    <h1 class="mag-title" data-title="{meta['title']}">{meta['title']}</h1>
    <p class="mag-subtitle">{meta['subtitle']}</p>
  </div>
  <div class="masthead-right">
    <div class="masthead-meta">
      {"<br>".join([meta['issn'], meta['issue'], meta['topic']])}
    </div>
  </div>
  <div class="masthead-rule"></div>
</header>

<!-- TOC -->
{toc_html}

<!-- Body -->
<main class="mag-body">
{sections_html}
</main>

<!-- Footer -->
<footer class="mag-footer">
  <div class="footer-rule"></div>
  <div class="footer-left">© 2024 One-Pager Generator &nbsp;·&nbsp; All rights reserved</div>
  <div class="footer-center">{meta['issn']} &nbsp;·&nbsp; Printed on recycled pixels</div>
  <div class="footer-right">{meta['title']} &nbsp;·&nbsp; {meta['issue']}</div>
</footer>

<script>
// Progress bar
const bar = document.getElementById('progress-bar');
window.addEventListener('scroll', () => {{
  const pct = window.scrollY / (document.body.scrollHeight - window.innerHeight) * 100;
  bar.style.width = pct + '%';
}});

// TOC click smooth scroll
document.querySelectorAll('.toc-item').forEach((item, i) => {{
  item.addEventListener('click', () => {{
    const sections = document.querySelectorAll('.mag-section');
    if (sections[i]) sections[i].scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }});
}});

// TOC active on scroll
const sections = document.querySelectorAll('.mag-section');
const tocItems = document.querySelectorAll('.toc-item');
const observer = new IntersectionObserver((entries) => {{
  entries.forEach(e => {{
    if (e.isIntersecting) {{
      const idx = Array.from(sections).indexOf(e.target);
      tocItems.forEach(t => t.classList.remove('active'));
      if (tocItems[idx]) tocItems[idx].classList.add('active');
    }}
  }});
}}, {{ threshold: 0.3 }});
sections.forEach(s => observer.observe(s));
</script>
</body>
</html>"""

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 render.py <input.json> [output.html]")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else input_path.with_suffix(".html")

    with open(input_path, encoding="utf-8") as f:
        data = json.load(f)

    html = render(data)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✓ {output_path}")

if __name__ == "__main__":
    main()
