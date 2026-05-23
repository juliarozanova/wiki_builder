# Default theme - the original wiki_builder green/navy/teal palette

DEFAULT_LIGHT = """
[data-theme="default-light"] {
  --navy: #364060; --teal: #1d8870; --green: #38aa55;
  --yellow: #b7db70; --cream: #edf5c0;
  --bg: #f4f8e6; --bg-card: #ffffff; --bg-code: #e2ecbe;
  --text: #22300e; --text-muted: #4e6a40; --border: #c2d690;
  --link: #1d8870; --shadow: 0 2px 12px rgba(54,64,96,0.10);
  --h1: #364060; --h2: #1d8870; --h3: #38aa55;
  --sb-bg: #364060; --sb-bg-header: #2d3550;
  --sb-border: rgba(183,219,112,0.15); --sb-text: #c8dab0;
  --sb-text-muted: #7888a8; --sb-section: #b7db70;
  --sb-hover: rgba(183,219,112,0.10); --sb-active-bg: rgba(183,219,112,0.20);
  --sb-active-bar: #b7db70; --sb-active-text: #edf5c0;
  --tag-bg: rgba(29,136,112,0.12); --tag-text: #1d8870;
  --tag-border: rgba(29,136,112,0.35);
  --th-bg: #364060; --th-text: #edf5c0;
  --code-color: #1d8870;
  --pre-border-left-color: #1d8870;
  --tr-even-bg: rgba(29,136,112,0.06);
  --blockquote-bg: rgba(29,136,112,0.06);
  --page-section-color: #1d8870;
  --fc-label-a-bg: #364060;
  --fc-a-bg: rgba(29,136,112,0.07);
  --tm-a-bg: rgba(29,136,112,0.07);
}
"""

DEFAULT_DARK = """
[data-theme="default-dark"] {
  --navy: #364060; --teal: #1d8870; --green: #38aa55;
  --yellow: #b7db70; --cream: #edf5c0;
  --bg: #0d1e24; --bg-card: #122830; --bg-code: #192e38;
  --text: #c4ddd6; --text-muted: #4e7e8a; --border: #1e3c48;
  --link: #b7db70; --shadow: 0 2px 16px rgba(0,0,0,0.5);
  --h1: #dff0e8; --h2: #b7db70; --h3: #38aa55;
  --sb-bg: #080e1a; --sb-bg-header: #060a14;
  --sb-border: rgba(29,136,112,0.18); --sb-text: #7aaab8;
  --sb-text-muted: #384858; --sb-section: #4a8898;
  --sb-hover: rgba(183,219,112,0.07); --sb-active-bg: rgba(183,219,112,0.14);
  --sb-active-bar: #b7db70; --sb-active-text: #edf5c0;
  --tag-bg: rgba(183,219,112,0.10); --tag-text: #b7db70;
  --tag-border: rgba(183,219,112,0.28);
  --th-bg: #162830; --th-text: #b7db70;
  --code-color: #b7db70;
  --pre-border-left-color: #b7db70;
  --tr-even-bg: rgba(183,219,112,0.07);
  --blockquote-bg: rgba(183,219,112,0.08);
  --page-section-color: #38aa55;
  --fc-label-a-bg: #2a4a5a;
  --fc-a-bg: rgba(183,219,112,0.05);
  --tm-a-bg: rgba(183,219,112,0.05);
}
"""

THEMES = [
    {"id": "default-light", "label": "Default Light", "css": DEFAULT_LIGHT},
    {"id": "default-dark",  "label": "Default Dark",  "css": DEFAULT_DARK},
]
