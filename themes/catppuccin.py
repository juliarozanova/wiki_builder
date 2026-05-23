# Catppuccin themes - https://catppuccin.com/palette

CATPPUCCIN_LATTE = """
[data-theme="catppuccin-latte"] {
  --navy: #ccd0da; --teal: #179299; --green: #40a02b;
  --yellow: #df8e1d; --cream: #eff1f5;
  --bg: #eff1f5; --bg-card: #e6e9ef; --bg-code: #dce0e8;
  --text: #4c4f69; --text-muted: #6c6f85; --border: #bcc0cc;
  --link: #1e66f5; --shadow: 0 2px 12px rgba(76,79,105,0.12);
  --h1: #4c4f69; --h2: #1e66f5; --h3: #179299;
  --sb-bg: #dce0e8; --sb-bg-header: #ccd0da;
  --sb-border: rgba(76,79,105,0.20); --sb-text: #5c5f77;
  --sb-text-muted: #9ca0b0; --sb-section: #8839ef;
  --sb-hover: rgba(30,102,245,0.08); --sb-active-bg: rgba(30,102,245,0.12);
  --sb-active-bar: #1e66f5; --sb-active-text: #4c4f69;
  --tag-bg: rgba(23,146,153,0.10); --tag-text: #179299;
  --tag-border: rgba(23,146,153,0.35);
  --th-bg: #ccd0da; --th-text: #4c4f69;
  --code-color: #179299;
  --pre-border-left-color: #1e66f5;
  --tr-even-bg: rgba(30,102,245,0.05);
  --blockquote-bg: rgba(30,102,245,0.06);
  --page-section-color: #8839ef;
  --fc-label-a-bg: #acb0be;
  --fc-a-bg: rgba(23,146,153,0.08);
  --tm-a-bg: rgba(23,146,153,0.08);
}
"""

CATPPUCCIN_MOCHA = """
[data-theme="catppuccin-mocha"] {
  --navy: #313244; --teal: #94e2d5; --green: #a6e3a1;
  --yellow: #f9e2af; --cream: #cdd6f4;
  --bg: #1e1e2e; --bg-card: #181825; --bg-code: #11111b;
  --text: #cdd6f4; --text-muted: #a6adc8; --border: #313244;
  --link: #89b4fa; --shadow: 0 2px 16px rgba(0,0,0,0.5);
  --h1: #cdd6f4; --h2: #89b4fa; --h3: #a6e3a1;
  --sb-bg: #11111b; --sb-bg-header: #181825;
  --sb-border: rgba(137,180,250,0.15); --sb-text: #bac2de;
  --sb-text-muted: #585b70; --sb-section: #cba6f7;
  --sb-hover: rgba(137,180,250,0.08); --sb-active-bg: rgba(137,180,250,0.15);
  --sb-active-bar: #89b4fa; --sb-active-text: #cdd6f4;
  --tag-bg: rgba(148,226,213,0.12); --tag-text: #94e2d5;
  --tag-border: rgba(148,226,213,0.30);
  --th-bg: #313244; --th-text: #cdd6f4;
  --code-color: #94e2d5;
  --pre-border-left-color: #89b4fa;
  --tr-even-bg: rgba(137,180,250,0.06);
  --blockquote-bg: rgba(137,180,250,0.08);
  --page-section-color: #cba6f7;
  --fc-label-a-bg: #45475a;
  --fc-a-bg: rgba(148,226,213,0.07);
  --tm-a-bg: rgba(148,226,213,0.07);
}
"""

THEMES = [
    {"id": "catppuccin-latte", "label": "Catppuccin Latte", "css": CATPPUCCIN_LATTE},
    {"id": "catppuccin-mocha", "label": "Catppuccin Mocha", "css": CATPPUCCIN_MOCHA},
]
