# wiki_builder

Converts an Obsidian-style markdown vault into a single self-contained `.html` file.

## Usage

```bash
python3 wiki_builder/build.py <vault_dir> <output.html> [title]
```

**Examples:**

```bash
# Build knowledge_wiki/ → knowledge_wiki.html
python3 wiki_builder/build.py knowledge_wiki/ knowledge_wiki.html "Knowledge Wiki"

# Title defaults to the folder name if omitted
python3 wiki_builder/build.py knowledge_wiki/ knowledge_wiki.html
```

Open the output file directly in any browser — no server needed.

## Features

- `[[wikilinks]]` resolved to in-page navigation; broken links shown with a dashed underline
- Sidebar organised by first-depth subfolder, collapsible per section
- Full-text search with highlighted snippets
- `#tags` rendered as chips
- Tables, fenced code blocks, blockquotes
- Light / dark theme toggle (preference saved in `localStorage`)
- Math rendering via `$...$` (inline) and `$$...$$` (display) — see note below

## Math rendering and offline use

Math is rendered in the browser by [KaTeX](https://katex.org/), loaded at runtime from the jsDelivr CDN:

```
https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css
https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js
```

**This means the output file requires an internet connection to render math.** All other content (text, navigation, search, themes) works fully offline.

### Making math work offline

To remove the CDN dependency, replace the two CDN references in `build.py` with self-hosted or inlined assets:

1. Download the KaTeX release from `https://github.com/KaTeX/KaTeX/releases` and place the `katex/` folder next to your output HTML, then change the `<link>` and `<script>` `src`/`href` attributes to relative paths (e.g. `katex/katex.min.css`).

2. Or inline the CSS and JS directly into `build.py` as strings — at the cost of adding ~300 KB to every built file.

The two lines to change are in `HTML_TEMPLATE` near the bottom of `build.py`:

```python
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
...
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
```

## Dependencies

Requires the `markdown` Python package:

```bash
pip install markdown
```
