#!/usr/bin/env python3
"""
wiki_builder/build.py
Build a single-file HTML wiki from an Obsidian-style markdown vault.

Usage:
    python3 wiki_builder/build.py <vault_dir> <output.html> [title]
"""

import sys
import os
import re
import json
import html
from pathlib import Path
import markdown
from markdown.extensions.tables import TableExtension
from markdown.extensions.fenced_code import FencedCodeExtension

sys.path.insert(0, str(Path(__file__).parent))
from themes import THEMES, THEMES_CSS


# ─── Helpers ──────────────────────────────────────────────────────────────────

def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9-]", "-", name.lower()).strip("-")


def resolve_wikilinks(text: str, all_slugs: set) -> str:
    def replace(m):
        target = m.group(1).strip()
        slug = slugify(target)
        exists = slug in all_slugs
        cls = "wikilink" if exists else "wikilink broken"
        label = m.group(2).strip() if m.group(2) else target
        return (
            f'<a class="{cls}" href="#{slug}" data-target="{html.escape(slug)}">'
            f'{html.escape(label)}</a>'
        )
    return re.sub(r"\[\[([^\]|#]+)(?:\|([^\]]+))?\]\]", replace, text)


def embed_svgs(text: str, svgs: dict) -> str:
    """Replace ![[name.svg]] with inline SVG markup."""
    def replace(m):
        stem = Path(m.group(1).strip()).stem
        if stem in svgs:
            return f'<div class="svg-embed">{svgs[stem]}</div>'
        return f'<span class="broken-embed">⚠ {html.escape(m.group(1))} not found</span>'
    return re.sub(r"!\[\[([^\]]+\.svg)\]\]", replace, text)


def extract_flashcards(raw: str) -> list:
    """Parse ## Flashcards section into list of {q, a} dicts."""
    m = re.search(r"^## Flashcards\s*\n(.*)", raw, re.MULTILINE | re.DOTALL)
    if not m:
        return []
    block = m.group(1)
    cards = []
    for qm in re.finditer(r"Q:\s*(.+?)\nA:\s*(.+?)(?=\nQ:|\Z)", block, re.DOTALL):
        cards.append({"q": qm.group(1).strip(), "a": qm.group(2).strip()})
    return cards


def render_inline_md(text: str) -> str:
    """Render a short markdown string (inline code, bold, math) to HTML.
    Strips the wrapping <p>...</p> so the result is inline-safe."""
    text, placeholders = protect_math(text)
    md = markdown.Markdown(extensions=[FencedCodeExtension(), "sane_lists"])
    result = md.convert(text)
    result = restore_math(result, placeholders)
    # Strip outer <p> tag added by markdown for single-paragraph input
    result = re.sub(r"^\s*<p>(.*)</p>\s*$", r"\1", result, flags=re.DOTALL)
    
    return result


def render_flashcards_html(cards: list) -> str:
    if not cards:
        return ""
    items = ""
    for i, c in enumerate(cards):
        q_html = render_inline_md(c["q"])
        a_html = render_inline_md(c["a"])
        items += (
            f'<div class="fc" onclick="this.classList.toggle(\'open\')">'
            f'<div class="fc-q">'
            f'<span class="fc-label">Q</span>'
            f'<div class="fc-text">{q_html}</div>'
            f'<span class="fc-hint">click to reveal</span>'
            f'</div>'
            f'<div class="fc-a">'
            f'<span class="fc-label fc-label-a">A</span>'
            f'<div class="fc-text">{a_html}</div>'
            f'</div>'
            f'</div>'
        )
    return f'<div class="fc-section"><h2 class="fc-heading">Flashcards</h2>{items}</div>'


# ─── Vault loading ─────────────────────────────────────────────────────────────

def extract_title_from_markdown(raw: str) -> str:
    """Extract title from first # heading in markdown, fallback to filename."""
    m = re.search(r"^#\s+(.+?)(?:\n|$)", raw, re.MULTILINE)
    return m.group(1).strip() if m else None


def load_vault(vault_dir: Path) -> tuple:
    """Returns (pages dict, svgs dict)."""
    pages = {}
    svgs = {}
    section_titles = {}  # Map section folder name to its pretty title from README

    for path in sorted(vault_dir.rglob("*")):
        if path.is_dir():
            continue
        if path.suffix == ".svg":
            svgs[path.stem] = path.read_text(encoding="utf-8")
            continue
        if path.suffix != ".md":
            continue

        rel = path.relative_to(vault_dir)
        parts = rel.parts
        raw = path.read_text(encoding="utf-8")

        # Extract title from first # heading, fallback to filename
        title = extract_title_from_markdown(raw)
        if not title:
            title = path.stem

        slug = slugify(title)
        section_folder = parts[0] if len(parts) > 1 else ""

        # For README.md files, cache the section title and skip adding to pages
        if path.name == "README.md" and section_folder and section_folder not in section_titles:
            section_titles[section_folder] = title
            continue  # Don't add README to pages dict

        plain = re.sub(r"[#*_`\[\]>~]", "", raw)
        plain = re.sub(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]", r"\1", plain)

        # Strip flashcard section from plain-text index
        plain = re.sub(r"^## Flashcards\s*\n.*", "", plain, flags=re.MULTILINE | re.DOTALL)

        pages[slug] = {
            "title": title,
            "slug": slug,
            "section": section_folder,
            "raw": raw,
            "plain": plain,
        }

    return pages, svgs, section_titles


# ─── Page conversion ───────────────────────────────────────────────────────────

def protect_math(text: str) -> tuple:
    """Replace $$...$$ and $...$ with placeholders to shield from markdown."""
    placeholders = []

    def store(kind, content):
        idx = len(placeholders)
        placeholders.append((kind, content))
        return f"MATHPLACEHOLDER{idx}ENDMATH"

    # Display math first ($$...$$) so inner $ aren't matched as inline
    text = re.sub(r"\$\$(.+?)\$\$",
                  lambda m: "\n\n" + store("display", m.group(1)) + "\n\n",
                  text, flags=re.DOTALL)
    # Inline math — no newlines inside, no leading/trailing space
    text = re.sub(r"\$([^$\n]+?)\$",
                  lambda m: store("inline", m.group(1)),
                  text)
    return text, placeholders


def restore_math(html_text: str, placeholders: list) -> str:
    """Replace placeholders with KaTeX-ready span elements."""
    for i, (kind, expr) in enumerate(placeholders):
        escaped = html.escape(expr, quote=True)
        if kind == "display":
            tag = f'<span class="math-display" data-math="{escaped}"></span>'
        else:
            tag = f'<span class="math-inline" data-math="{escaped}"></span>'
        html_text = html_text.replace(f"MATHPLACEHOLDER{i}ENDMATH", tag)
    return html_text


def convert_page(md_text: str, all_slugs: set, svgs: dict) -> tuple:
    """Returns (html_content, flashcards_list)."""
    cards = extract_flashcards(md_text)

    # Strip flashcard section before rendering
    md_text = re.sub(r"^## Flashcards\s*\n.*", "", md_text, flags=re.MULTILINE | re.DOTALL)

    # Embed SVG files
    md_text = embed_svgs(md_text, svgs)

    # Protect math before markdown (prevents _ * etc. from mangling LaTeX)
    md_text, math_placeholders = protect_math(md_text)

    # Tag chips
    def tag_line(m):
        tags = m.group(0).split()
        chips = " ".join(
            f'<span class="tag">{t}</span>' for t in tags if t.startswith("#")
        )
        return f'<p class="tags">{chips}</p>'

    md_text = re.sub(r"^(#\w[\w/-]*)(\s+#\w[\w/-]*)*$", tag_line, md_text, flags=re.MULTILINE)
    md_text = resolve_wikilinks(md_text, all_slugs)

    md = markdown.Markdown(
        extensions=[TableExtension(), FencedCodeExtension(), "nl2br", "sane_lists"]
    )
    content_html = md.convert(md_text)
    content_html = restore_math(content_html, math_placeholders)

    return content_html + render_flashcards_html(cards), cards


# ─── CSS layout (colour-agnostic; theme colours live in themes/) ────────────────

CSS_LAYOUT = r"""
:root {
  --radius:    6px;
  --sidebar-w: 270px;
  --font-sans: 'Inter', 'Segoe UI', system-ui, sans-serif;
  --font-mono: 'Fira Code', 'Cascadia Code', 'Consolas', monospace;
  --trans:     0.18s ease;
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html { font-size: 16px; }
body {
  display: flex; min-height: 100vh;
  background: var(--bg); color: var(--text);
  font-family: var(--font-sans); line-height: 1.7;
  transition: background var(--trans), color var(--trans);
}

/* ── Sidebar ── */
#sidebar {
  width: var(--sidebar-w); min-width: var(--sidebar-w);
  background: var(--sb-bg); border-right: 1px solid var(--sb-border);
  display: flex; flex-direction: column;
  height: 100vh; position: sticky; top: 0; overflow: hidden;
  transition: background var(--trans);
}
#sidebar-header {
  padding: 18px 16px 12px;
  background: var(--sb-bg-header);
  border-bottom: 1px solid var(--sb-border); flex-shrink: 0;
}
#wiki-title {
  font-size: 0.95rem; font-weight: 700; letter-spacing: 0.04em;
  text-transform: uppercase; color: var(--yellow);
  margin-bottom: 10px; cursor: pointer; user-select: none;
}
#search-wrap { position: relative; }
#search {
  width: 100%; padding: 7px 10px 7px 32px;
  border: 1px solid var(--sb-border); border-radius: var(--radius);
  background: rgba(255,255,255,0.07); color: var(--sb-text);
  font-size: 0.85rem; outline: none;
  transition: border-color var(--trans), background var(--trans);
}
#search::placeholder { color: var(--sb-text-muted); }
#search:focus { border-color: var(--yellow); background: rgba(255,255,255,0.11); }
#search-icon {
  position: absolute; left: 9px; top: 50%; transform: translateY(-50%);
  color: var(--sb-text-muted); pointer-events: none; font-size: 0.85rem;
}
#nav { flex: 1; overflow-y: auto; padding: 8px 0 16px; }
#nav::-webkit-scrollbar { width: 4px; }
#nav::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.12); border-radius: 2px; }

/* Test Me! link at top of nav */
#testme-link {
  display: flex; align-items: center; gap: 8px;
  margin: 8px 10px 4px;
  padding: 8px 12px;
  background: rgba(183,219,112,0.12);
  border: 1px solid rgba(183,219,112,0.3);
  border-radius: var(--radius);
  color: var(--yellow); font-size: 0.86rem; font-weight: 700;
  cursor: pointer; user-select: none;
  transition: background var(--trans), border-color var(--trans);
}
#testme-link:hover { background: rgba(183,219,112,0.22); border-color: var(--yellow); }
#testme-link.active { background: rgba(183,219,112,0.25); border-color: var(--yellow); }

.section-header {
  display: flex; align-items: center; gap: 6px;
  padding: 10px 16px 4px; font-size: 0.68rem; font-weight: 700;
  letter-spacing: 0.10em; text-transform: uppercase;
  color: var(--sb-section); cursor: pointer; user-select: none;
  transition: color var(--trans);
}
.section-header:hover { color: var(--yellow); }
.section-arrow { font-size: 0.58rem; transition: transform var(--trans); }
.section-header.collapsed .section-arrow { transform: rotate(-90deg); }
.section-pages.collapsed { display: none; }
.nav-item {
  display: block; padding: 5px 16px 5px 28px; font-size: 0.86rem;
  color: var(--sb-text); text-decoration: none;
  border-left: 2px solid transparent; cursor: pointer;
  transition: background var(--trans), border-color var(--trans), color var(--trans);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.nav-item:hover { background: var(--sb-hover); color: var(--cream); }
.nav-item.active {
  border-left-color: var(--sb-active-bar);
  background: var(--sb-active-bg); color: var(--sb-active-text); font-weight: 600;
}
.search-match em {
  background: rgba(183,219,112,0.25); color: var(--cream);
  font-style: normal; border-radius: 2px; padding: 0 2px;
}
.search-snippet {
  display: block; font-size: 0.75rem; color: var(--sb-text-muted);
  padding: 2px 16px 6px 28px; line-height: 1.4; white-space: normal;
}
#sidebar-footer {
  padding: 10px 16px; background: var(--sb-bg-header);
  border-top: 1px solid var(--sb-border);
  display: flex; align-items: center; flex-shrink: 0;
}
#theme-select-wrap {
  position: relative; width: 100%;
}
#theme-select-btn {
  display: flex; align-items: center; justify-content: space-between;
  background: var(--sb-bg-header); border: 1px solid var(--sb-border);
  border-radius: var(--radius); padding: 5px 8px; font-size: 0.78rem;
  cursor: pointer; color: var(--sb-text); user-select: none;
  transition: border-color var(--trans), color var(--trans);
}
#theme-select-wrap:hover #theme-select-btn,
#theme-select-wrap.open #theme-select-btn { border-color: var(--sb-active-bar); }
.theme-select-arrow { font-size: 0.65rem; transition: transform var(--trans); }
#theme-select-wrap.open .theme-select-arrow { transform: rotate(180deg); }
#theme-select-dropdown {
  display: none; position: absolute; bottom: calc(100% + 4px); left: 0; right: 0;
  background: var(--sb-bg-header); border: 1px solid var(--sb-active-bar);
  border-radius: var(--radius); overflow: hidden;
  z-index: 100; box-shadow: var(--shadow);
}
#theme-select-wrap.open #theme-select-dropdown { display: block; }
.theme-option {
  padding: 6px 8px; font-size: 0.78rem; color: var(--sb-text);
  cursor: pointer; transition: background var(--trans), color var(--trans);
}
.theme-option:hover { background: var(--sb-hover); color: var(--cream); }
.theme-option.selected {
  background: var(--sb-active-bg); color: var(--sb-active-text); font-weight: 600;
}

/* ── Main content ── */
#main { flex: 1; overflow-y: auto; padding: 40px 52px 80px; max-width: 820px; }
#page-content { animation: fadein 0.18s ease; }
@keyframes fadein { from { opacity:0; transform:translateY(6px); } to { opacity:1; } }

#page-content h1 { font-size:2rem; font-weight:800; line-height:1.25; color:var(--h1); margin-bottom:4px; letter-spacing:-0.01em; }
#page-content h2 { font-size:1.2rem; font-weight:700; margin-top:2em; margin-bottom:0.5em; padding-bottom:5px; border-bottom:2px solid currentColor; color:var(--h2); opacity:0.92; }
#page-content h3 { font-size:1.02rem; font-weight:700; margin-top:1.5em; margin-bottom:0.35em; color:var(--h3); }
#page-content h4 { font-size:0.95rem; font-weight:600; margin-top:1.2em; margin-bottom:0.3em; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.05em; }
#page-content p { margin-bottom:1em; }
#page-content ul, #page-content ol { margin:0.6em 0 1em 1.4em; }
#page-content li { margin-bottom:0.25em; }

#page-content a.wikilink { color:var(--link); text-decoration:none; border-bottom:1px solid currentColor; padding-bottom:1px; opacity:0.85; transition:opacity var(--trans); }
#page-content a.wikilink:hover { opacity:1; }
#page-content a.wikilink.broken { color:var(--text-muted); border-bottom-style:dashed; opacity:0.7; }

.tags { margin-bottom:0.8em !important; display:flex; flex-wrap:wrap; gap:6px; }
.tag { display:inline-block; background:var(--tag-bg); color:var(--tag-text); border:1px solid var(--tag-border); border-radius:99px; padding:1px 10px; font-size:0.74rem; font-weight:600; letter-spacing:0.04em; }

#page-content hr { border:none; border-top:1px solid var(--border); margin:1em 0 1.6em; }

#page-content code { font-family:var(--font-mono); font-size:0.84em; background:var(--bg-code); padding:2px 5px; border-radius:3px; color:var(--code-color); }
#page-content pre { background:var(--bg-code); border:1px solid var(--border); border-left:3px solid var(--pre-border-left-color); border-radius:var(--radius); padding:14px 16px; overflow-x:auto; margin:1em 0; font-size:0.85rem; line-height:1.6; }
#page-content pre code { background:none; padding:0; font-size:inherit; color:inherit; }
/* Syntax highlighting */
#page-content .hljs { background: inherit; color: inherit; padding: 0; }
#page-content .hljs-attr { color: #e45649; }
#page-content .hljs-literal { color: #0184bc; }
#page-content .hljs-number { color: #986801; }
#page-content .hljs-string { color: #50a14f; }
#page-content .hljs-title { color: #4078f2; }
#page-content .hljs-params { color: #383a42; }
#page-content .hljs-built_in { color: #c18401; }
#page-content .hljs-keyword { color: #a626a4; }
#page-content .hljs-comment { color: #a0a1a7; font-style: italic; }

#page-content table { border-collapse:collapse; width:100%; margin:1.2em 0; font-size:0.9rem; border:1px solid var(--border); border-radius:var(--radius); overflow:hidden; }
#page-content th { background:var(--th-bg); color:var(--th-text); font-weight:700; text-align:left; padding:8px 13px; border-bottom:2px solid var(--border); }
#page-content td { padding:7px 13px; border-bottom:1px solid var(--border); }
#page-content tr:last-child td { border-bottom:none; }
#page-content tr:nth-child(even) td { background:var(--tr-even-bg); }

#page-content blockquote { border-left:3px solid var(--yellow); padding:10px 16px; margin:1.2em 0; color:var(--text-muted); background:var(--blockquote-bg); border-radius:0 var(--radius) var(--radius) 0; }

#page-section { font-size:0.75rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; color:var(--page-section-color); margin-bottom:4px; }

#placeholder { display:flex; flex-direction:column; align-items:center; justify-content:center; min-height:50vh; text-align:center; color:var(--text-muted); gap:12px; }
#placeholder h2 { font-size:1.5rem; color:var(--text); }

/* ── SVG embeds ── */
.svg-embed { margin: 1.4em 0; overflow-x: auto; }
.svg-embed svg { max-width: 100%; height: auto; display: block; }
.broken-embed { font-size: 0.85rem; color: var(--text-muted); border: 1px dashed var(--border); padding: 6px 10px; border-radius: var(--radius); display: inline-block; }

/* ── Flashcards (per-page) ── */
.fc-section { margin-top: 2.5em; border-top: 2px solid var(--border); padding-top: 1.5em; }
.fc-heading { font-size: 1.1rem !important; font-weight: 700 !important; color: var(--h2) !important; margin-bottom: 1em !important; border-bottom: none !important; padding-bottom: 0 !important; margin-top: 0 !important; }
.fc {
  border: 1px solid var(--border); border-radius: var(--radius);
  margin-bottom: 0.7em; cursor: pointer; overflow: hidden;
  transition: border-color var(--trans);
}
.fc:hover { border-color: var(--teal); }
.fc.open { border-color: var(--teal); }
.fc-q, .fc-a {
  padding: 12px 16px;
  display: flex; align-items: flex-start; gap: 10px;
  font-size: 0.92rem;
}
.fc-q { background: var(--bg-card); }
.fc-a {
  display: none; background: var(--fc-a-bg);
  border-top: 1px solid var(--border);
}
.fc.open .fc-a { display: flex; }
.fc-label {
  flex-shrink: 0; font-size: 0.65rem; font-weight: 800;
  letter-spacing: 0.1em; text-transform: uppercase;
  background: var(--teal); color: var(--cream);
  border-radius: 3px; padding: 1px 6px; margin-top: 2px;
}
.fc-label-a { background: var(--fc-label-a-bg); }
.fc-text {
  flex: 1; line-height: 1.5;
}
.fc-hint {
  margin-left: auto; font-size: 0.72rem; color: var(--text-muted);
  font-style: italic; flex-shrink: 0; margin-top: 2px;
  transition: opacity var(--trans);
}
.fc.open .fc-hint { opacity: 0; }
.fc-text code {
  padding: 2px 4px; font-size: 0.88em; white-space: nowrap;
}
.fc-text .math-inline {
  display: inline; margin: 0 1px; white-space: nowrap;
}
.fc-text .math-display {
  display: block; margin: 0.5em 0; text-align: center;
}

/* ── Test Me! page ── */
#tm-wrap {
  max-width: 620px; margin: 0 auto; padding: 20px 0 60px;
}
#tm-wrap h1 { font-size: 2rem; font-weight: 800; color: var(--h1); margin-bottom: 4px; }
#tm-meta {
  display: flex; gap: 16px; align-items: center;
  margin-bottom: 1.6em; font-size: 0.85rem; color: var(--text-muted);
}
#tm-score-badge {
  background: var(--teal); color: var(--cream);
  border-radius: 99px; padding: 2px 12px; font-size: 0.8rem; font-weight: 700;
}
.tm-card {
  border: 1px solid var(--border); border-radius: var(--radius);
  overflow: hidden; margin-bottom: 1.2em;
  box-shadow: var(--shadow);
}
.tm-q-block {
  padding: 22px 24px; background: var(--bg-card);
}
.tm-qlabel {
  font-size: 0.65rem; font-weight: 800; letter-spacing: 0.1em;
  text-transform: uppercase; color: var(--teal); margin-bottom: 10px;
}
#tm-q-text { font-size: 1.05rem; line-height: 1.55; color: var(--text); }
#tm-source { font-size: 0.75rem; color: var(--text-muted); margin-top: 10px; font-style: italic; }
.tm-a-block {
  padding: 20px 24px;
  background: var(--tm-a-bg);
  border-top: 1px solid var(--border);
}
.tm-alabel {
  font-size: 0.65rem; font-weight: 800; letter-spacing: 0.1em;
  text-transform: uppercase; color: var(--green); margin-bottom: 8px;
}
#tm-a-text { font-size: 0.97rem; line-height: 1.55; color: var(--text); }
.tm-hidden { display: none !important; }

#tm-btn-reveal {
  width: 100%; padding: 11px; border-radius: var(--radius);
  border: 1px solid var(--teal); background: rgba(29,136,112,0.12);
  color: var(--teal); font-size: 0.95rem; font-weight: 600;
  cursor: pointer; transition: background var(--trans);
}
#tm-btn-reveal:hover { background: rgba(29,136,112,0.22); }

#tm-judge { display: flex; gap: 10px; margin-top: 0; }
#tm-btn-correct, #tm-btn-wrong {
  flex: 1; padding: 11px; border-radius: var(--radius);
  font-size: 0.95rem; font-weight: 600; cursor: pointer;
  border: 1px solid; transition: background var(--trans);
}
#tm-btn-correct { border-color: var(--green); background: rgba(56,170,85,0.12); color: var(--green); }
#tm-btn-correct:hover { background: rgba(56,170,85,0.22); }
#tm-btn-wrong { border-color: #c06060; background: rgba(192,96,96,0.10); color: #c06060; }
#tm-btn-wrong:hover { background: rgba(192,96,96,0.20); }

#tm-restart {
  margin-top: 1em; background: none; border: 1px solid var(--sb-border);
  border-radius: var(--radius); padding: 7px 16px; font-size: 0.82rem;
  color: var(--text-muted); cursor: pointer; transition: border-color var(--trans), color var(--trans);
}
#tm-restart:hover { border-color: var(--yellow); color: var(--yellow); }

.tm-progress-bar {
  height: 4px; background: var(--border); border-radius: 2px; margin-bottom: 1.4em; overflow: hidden;
}
.tm-progress-fill {
  height: 100%; background: var(--teal); border-radius: 2px;
  transition: width 0.25s ease;
}

.tm-finish {
  text-align: center; padding: 40px 24px;
}
.tm-finish h2 { font-size: 1.8rem; color: var(--h1); margin-bottom: 8px; }
.tm-finish .tm-final-score { font-size: 3rem; font-weight: 800; color: var(--teal); line-height: 1; margin: 16px 0 8px; }
.tm-finish p { color: var(--text-muted); }

@media (max-width: 700px) {
  body { flex-direction: column; }
  #sidebar { width:100%; min-width:unset; height:auto; position:relative; max-height:50vh; }
  #main { padding:24px 20px 60px; }
}

/* ── Math (KaTeX) ── */
.math-inline { display: inline; }
.math-display { display: block; text-align: center; margin: 1.2em 0; overflow-x: auto; }
.math-display .katex-display { margin: 0; }
"""


# ─── JavaScript ────────────────────────────────────────────────────────────────

JS = r"""
const PAGES = __PAGES_JSON__;
const SECTIONS = __SECTIONS_JSON__;
const ALL_FLASHCARDS = __FLASHCARDS_JSON__;

// ── Routing ──────────────────────────────────────────────────────────────────
function navigateTo(slug, pushState = true) {
  const page = PAGES[slug];
  if (!page) return showPlaceholder();

  document.getElementById('page-section').textContent = page.section || '';
  const contentEl = document.getElementById('page-content');
  contentEl.innerHTML = page.html;
  renderMath(contentEl);
  highlightCode(contentEl);

  document.querySelectorAll('a.wikilink').forEach(a => {
    a.addEventListener('click', e => { e.preventDefault(); navigateTo(a.dataset.target); });
  });

  document.querySelectorAll('.nav-item').forEach(el =>
    el.classList.toggle('active', el.dataset.slug === slug)
  );
  document.getElementById('testme-link').classList.remove('active');

  if (pushState) history.pushState({ slug }, '', '#' + slug);
  document.getElementById('main').scrollTop = 0;

  if (slug === '__testme__') {
    document.getElementById('testme-link').classList.add('active');
    document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
    tmInit();
  }
}

function showPlaceholder() {
  document.getElementById('page-section').textContent = '';
  document.getElementById('page-content').innerHTML = `
    <div id="placeholder">
      <div style="font-size:2.5rem">📖</div>
      <h2>Select a page from the sidebar</h2>
      <p>Use the search bar or browse by section.</p>
    </div>`;
}

// ── Search ───────────────────────────────────────────────────────────────────
function escapeRx(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }

function highlight(text, term) {
  if (!term) return text;
  return text.replace(new RegExp(escapeRx(term), 'gi'), m => `<em>${m}</em>`);
}

function snippet(plain, term, window = 80) {
  if (!term) return '';
  const idx = plain.toLowerCase().indexOf(term.toLowerCase());
  if (idx < 0) return '';
  const start = Math.max(0, idx - 30);
  const end = Math.min(plain.length, idx + window);
  return (start > 0 ? '…' : '') + highlight(plain.slice(start, end), term) + (end < plain.length ? '…' : '');
}

function renderNav(filter = '') {
  const nav = document.getElementById('nav');
  const q = filter.trim().toLowerCase();
  // Preserve testme-link
  const testmeLink = document.getElementById('testme-link');
  nav.innerHTML = '';
  nav.prepend(testmeLink);

  SECTIONS.forEach(({ name, slugs }) => {
    const matchingSlugs = q
      ? slugs.filter(s => {
          const p = PAGES[s];
          return p.title.toLowerCase().includes(q) || p.plain.toLowerCase().includes(q);
        })
      : slugs;
    if (matchingSlugs.length === 0) return;

    const sectionEl = document.createElement('div');
    sectionEl.className = 'nav-section';

    const header = document.createElement('div');
    header.className = 'section-header';
    header.innerHTML = `<span class="section-arrow">▼</span> ${name || 'General'}`;
    sectionEl.appendChild(header);

    const pages = document.createElement('div');
    pages.className = 'section-pages';

    matchingSlugs.forEach(slug => {
      const p = PAGES[slug];
      const item = document.createElement('a');
      item.className = 'nav-item search-match';
      item.dataset.slug = slug;
      item.href = '#' + slug;
      item.innerHTML = highlight(p.title, filter);
      item.addEventListener('click', e => { e.preventDefault(); navigateTo(slug); });
      pages.appendChild(item);
      if (q) {
        const snip = snippet(p.plain, filter);
        if (snip) {
          const s = document.createElement('span');
          s.className = 'search-snippet';
          s.innerHTML = snip;
          pages.appendChild(s);
        }
      }
    });

    sectionEl.appendChild(pages);
    nav.appendChild(sectionEl);

    header.addEventListener('click', () => {
      header.classList.toggle('collapsed');
      pages.classList.toggle('collapsed');
    });
  });

  const current = currentSlug();
  document.querySelectorAll('.nav-item').forEach(el =>
    el.classList.toggle('active', el.dataset.slug === current)
  );
}

function currentSlug() { return location.hash.slice(1) || ''; }

// ── Math rendering ───────────────────────────────────────────────────────────
function renderMath(container) {
  if (typeof katex === 'undefined') return;
  container.querySelectorAll('.math-inline').forEach(el => {
    try { katex.render(el.dataset.math, el, {throwOnError: false}); } catch(e) {}
  });
  container.querySelectorAll('.math-display').forEach(el => {
    try { katex.render(el.dataset.math, el, {throwOnError: false, displayMode: true}); } catch(e) {}
  });
}

// ── Code highlighting ────────────────────────────────────────────────────────
function highlightCode(container) {
  if (typeof hljs === 'undefined') {
    // Kill-switch: Stop polling after ~5 seconds if the CDN fails
    if (!window.hljsAttempts) window.hljsAttempts = 0;
    if (window.hljsAttempts++ > 50) return console.error('Highlight.js failed to load.');
    
    setTimeout(() => highlightCode(container), 100);
    return;
  }
  
  container.querySelectorAll('pre code').forEach(block => {
    delete block.dataset.highlighted; // Reset state for SPA routing
    hljs.highlightElement(block);     // Highlight.js will auto-detect or use Markdown's tags
  });
}

// ── Theme ────────────────────────────────────────────────────────────────────
function setTheme(t) {
  document.documentElement.dataset.theme = t;
  localStorage.setItem('wiki-theme', t);
  document.querySelectorAll('.theme-option').forEach(el => {
    el.classList.toggle('selected', el.dataset.value === t);
  });
  const active = document.querySelector(`.theme-option[data-value="${t}"]`);
  const labelEl = document.getElementById('theme-select-label');
  if (active && labelEl) labelEl.textContent = active.textContent;
}

// ── Test Me! ─────────────────────────────────────────────────────────────────
let _tmCards = [], _tmIdx = 0, _tmCorrect = 0, _tmAnswered = 0;

function tmInit() {
  _tmCards = [...ALL_FLASHCARDS].sort(() => Math.random() - 0.5);
  _tmIdx = 0; _tmCorrect = 0; _tmAnswered = 0;
  _tmShow();
}

function _tmShow() {
  const wrap = document.getElementById('tm-wrap');
  if (!wrap) return;
  if (_tmIdx >= _tmCards.length) { _tmFinish(); return; }

  const card = _tmCards[_tmIdx];
  const pct = Math.round(_tmIdx / _tmCards.length * 100);

  document.getElementById('tm-progress-fill').style.width = pct + '%';
  document.getElementById('tm-progress-text').textContent =
    `Card ${_tmIdx + 1} of ${_tmCards.length}`;
  document.getElementById('tm-score-badge').textContent =
    `${_tmCorrect} / ${_tmAnswered} correct`;
  document.getElementById('tm-q-text').innerHTML = card.qh || card.q;
  document.getElementById('tm-a-text').innerHTML = card.ah || card.a;
  renderMath(document.getElementById('tm-q-text'));
  renderMath(document.getElementById('tm-a-text'));
  
  // Highlight code blocks inside the flashcard
  highlightCode(document.getElementById('tm-q-text'));
  highlightCode(document.getElementById('tm-a-text'));

  document.getElementById('tm-source').textContent = 'From: ' + card.title;
  document.getElementById('tm-a-block').classList.add('tm-hidden');
  document.getElementById('tm-judge').classList.add('tm-hidden');
  document.getElementById('tm-btn-reveal').classList.remove('tm-hidden');
  document.getElementById('tm-card').style.display = '';
  document.getElementById('tm-finish-block').style.display = 'none';
}

function tmReveal() {
  document.getElementById('tm-a-block').classList.remove('tm-hidden');
  document.getElementById('tm-judge').classList.remove('tm-hidden');
  document.getElementById('tm-btn-reveal').classList.add('tm-hidden');
}

function tmScore(correct) {
  if (correct) _tmCorrect++;
  _tmAnswered++;
  _tmIdx++;
  _tmShow();
}

function _tmFinish() {
  const pct = _tmAnswered > 0 ? Math.round(_tmCorrect / _tmAnswered * 100) : 0;
  document.getElementById('tm-progress-fill').style.width = '100%';
  document.getElementById('tm-score-badge').textContent =
    `${_tmCorrect} / ${_tmAnswered} correct`;
  document.getElementById('tm-card').style.display = 'none';
  document.getElementById('tm-btn-reveal').classList.add('tm-hidden');
  document.getElementById('tm-judge').classList.add('tm-hidden');
  document.getElementById('tm-finish-block').style.display = '';
  document.getElementById('tm-finish-block').innerHTML = `
    <div class="tm-finish">
      <h2>Done! 🎉</h2>
      <div class="tm-final-score">${pct}%</div>
      <p>${_tmCorrect} of ${_tmAnswered} cards correct</p>
    </div>`;
}

// ── Init ─────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  let _t = localStorage.getItem('wiki-theme') || 'default-light';
  if (_t === 'light') _t = 'default-light';
  if (_t === 'dark')  _t = 'default-dark';
  setTheme(_t);
  const themeWrap = document.getElementById('theme-select-wrap');
  document.getElementById('theme-select-btn').addEventListener('click', () => themeWrap.classList.toggle('open'));
  document.addEventListener('click', e => {
    if (!themeWrap.contains(e.target)) themeWrap.classList.remove('open');
  });
  document.querySelectorAll('.theme-option').forEach(el => {
    el.addEventListener('click', () => { setTheme(el.dataset.value); themeWrap.classList.remove('open'); });
  });
  document.getElementById('wiki-title').addEventListener('click', () => {
    history.pushState({}, '', location.pathname);
    showPlaceholder();
    document.querySelectorAll('.nav-item, #testme-link').forEach(el => el.classList.remove('active'));
  });

  const searchEl = document.getElementById('search');
  searchEl.addEventListener('input', () => renderNav(searchEl.value));

  document.getElementById('testme-link').addEventListener('click', () => {
    navigateTo('__testme__');
  });

  renderNav();

  const slug = currentSlug();
  if (slug && PAGES[slug]) navigateTo(slug, false);
  else showPlaceholder();

  window.addEventListener('popstate', e => {
    const s = e.state?.slug || currentSlug();
    if (s && PAGES[s]) navigateTo(s, false);
    else showPlaceholder();
  });
});
"""

# ─── Test Me! page HTML ────────────────────────────────────────────────────────

TESTME_HTML = """
<div id="tm-wrap">
  <h1>Test Me!</h1>
  <div id="tm-meta">
    <span id="tm-progress-text">Loading…</span>
    <span id="tm-score-badge">0 / 0 correct</span>
  </div>
  <div class="tm-progress-bar"><div class="tm-progress-fill" id="tm-progress-fill" style="width:0%"></div></div>

  <div class="tm-card" id="tm-card">
    <div class="tm-q-block">
      <div class="tm-qlabel">Question</div>
      <p id="tm-q-text"></p>
      <div id="tm-source"></div>
    </div>
    <div class="tm-a-block tm-hidden" id="tm-a-block">
      <div class="tm-alabel">Answer</div>
      <p id="tm-a-text"></p>
    </div>
  </div>

  <div id="tm-finish-block" style="display:none"></div>

  <button id="tm-btn-reveal" onclick="tmReveal()">Show Answer</button>
  <div id="tm-judge" class="tm-hidden">
    <button id="tm-btn-correct" onclick="tmScore(true)">✓ Got it</button>
    <button id="tm-btn-wrong"   onclick="tmScore(false)">✗ Still learning</button>
  </div>

  <button id="tm-restart" onclick="tmInit()">↺ Shuffle &amp; Restart</button>
</div>
"""


# ─── HTML template ─────────────────────────────────────────────────────────────

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en" data-theme="default-light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/atom-one-light.min.css">
  <style>
{css}
  </style>
</head>
<body>
  <nav id="sidebar">
    <div id="sidebar-header">
      <div id="wiki-title">{title}</div>
      <div id="search-wrap">
        <span id="search-icon">&#128269;</span>
        <input id="search" type="search" placeholder="Search pages…" autocomplete="off" />
      </div>
    </div>
    <div id="nav">
      <div id="testme-link">&#9733; Test Me!</div>
    </div>
    <div id="sidebar-footer">
      <div id="theme-select-wrap">
        <div id="theme-select-btn">
          <span id="theme-select-label">Default Light</span>
          <span class="theme-select-arrow">&#9662;</span>
        </div>
        <div id="theme-select-dropdown">
{theme_options}
        </div>
      </div>
    </div>
  </nav>

  <main id="main">
    <div id="page-section"></div>
    <div id="page-content"></div>
  </main>

  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
  <script defer src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
  <script>
{js}
  </script>
</body>
</html>
"""


# ─── Builder ───────────────────────────────────────────────────────────────────

def build(vault_dir: str, output: str, title: str = None):
    vault = Path(vault_dir).resolve()
    if not vault.is_dir():
        print(f"Error: {vault} is not a directory", file=sys.stderr)
        sys.exit(1)

    out = Path(output)
    if title is None:
        title = vault.name.replace("_", " ").replace("-", " ").title()

    print(f"Loading vault: {vault}")
    pages, svgs, section_titles = load_vault(vault)
    all_slugs = set(pages.keys())
    print(f"  Found {len(pages)} pages, {len(svgs)} SVG diagrams")

    all_flashcards = []

    for slug, page in pages.items():
        html_content, cards = convert_page(page["raw"], all_slugs, svgs)
        page["html"] = html_content
        page["flashcards"] = cards
        for c in cards:
            all_flashcards.append({
                "q": c["q"], "a": c["a"], "title": page["title"],
                "qh": render_inline_md(c["q"]), "ah": render_inline_md(c["a"]),
            })
        del page["raw"]

    print(f"  Found {len(all_flashcards)} flashcards across all pages")

    # Add Test Me! page
    pages["__testme__"] = {
        "title": "Test Me!",
        "slug": "__testme__",
        "section": "",
        "plain": "",
        "html": TESTME_HTML,
        "flashcards": [],
    }

    # Build section index (exclude __testme__ from nav sections)
    section_map = {}
    for slug, page in pages.items():
        if slug == "__testme__":
            continue
        sec = page["section"]
        section_map.setdefault(sec, []).append(slug)

    named = sorted(k for k in section_map if k)
    order = named + ([""] if "" in section_map else [])
    sections = [
        {
            "name": section_titles.get(sec, sec),  # Use pretty title from README if available
            "slugs": sorted(section_map[sec], key=lambda s: pages[s]["title"])
        }
        for sec in order
    ]

    pages_json = json.dumps(pages, ensure_ascii=False)
    sections_json = json.dumps(sections, ensure_ascii=False)
    flashcards_json = json.dumps(all_flashcards, ensure_ascii=False)

    js = (JS
          .replace("__PAGES_JSON__", pages_json)
          .replace("__SECTIONS_JSON__", sections_json)
          .replace("__FLASHCARDS_JSON__", flashcards_json))

    theme_options = "\n".join(
        f'          <div class="theme-option" data-value="{t["id"]}">{t["label"]}</div>'
        for t in THEMES
    )
    css = THEMES_CSS + CSS_LAYOUT
    html_out = HTML_TEMPLATE.format(
        title=html.escape(title), css=css, js=js, theme_options=theme_options
    )

    out.write_text(html_out, encoding="utf-8")
    size_kb = out.stat().st_size / 1024
    print(f"  Output: {out} ({size_kb:.1f} KB)")
    print("Done.")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    build(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)