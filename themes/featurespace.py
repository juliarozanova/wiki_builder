# Featurespace themes — based on the Featurespace / Visa brand palette
# Stripe colours (left → right): #3D1A5C · #7B2B8B · #CA1D72 · #E0231E · #F47820 · #F8A800

FEATURESPACE_LIGHT = """
[data-theme="featurespace-light"] {
  --navy: #3D1A5C; --teal: #CA1D72; --green: #F47820;
  --yellow: #F8A800; --cream: #FFF5EE;
  --bg: #F8F5FC; --bg-card: #FFFFFF; --bg-code: #EDE6F5;
  --text: #1A0E28; --text-muted: #6A4E82; --border: #DDD0EA;
  --link: #CA1D72; --shadow: 0 2px 12px rgba(61,26,92,0.12);
  --h1: #3D1A5C; --h2: #CA1D72; --h3: #E05010;
  --sb-bg: #3D1A5C; --sb-bg-header: #2E1245;
  --sb-border: rgba(248,168,0,0.18); --sb-text: #CDBCE0;
  --sb-text-muted: #7855A0; --sb-section: #F8A800;
  --sb-hover: rgba(248,168,0,0.10); --sb-active-bg: rgba(248,168,0,0.22);
  --sb-active-bar: #F8A800; --sb-active-text: #FFF5EE;
  --tag-bg: rgba(202,29,114,0.10); --tag-text: #CA1D72;
  --tag-border: rgba(202,29,114,0.35);
  --th-bg: #3D1A5C; --th-text: #FFF5EE;
  --code-color: #CA1D72;
  --pre-border-left-color: #CA1D72;
  --tr-even-bg: rgba(202,29,114,0.05);
  --blockquote-bg: rgba(202,29,114,0.06);
  --page-section-color: #CA1D72;
  --fc-label-a-bg: #3D1A5C;
  --fc-a-bg: rgba(202,29,114,0.07);
  --tm-a-bg: rgba(202,29,114,0.07);
}
"""

FEATURESPACE_DARK = """
[data-theme="featurespace-dark"] {
  --navy: #3D1A5C; --teal: #CA1D72; --green: #F47820;
  --yellow: #F8A800; --cream: #F0E4FF;
  --bg: #0C0812; --bg-card: #130E1C; --bg-code: #1A1228;
  --text: #EAD8F8; --text-muted: #7858A8; --border: #271640;
  --link: #F8A800; --shadow: 0 2px 16px rgba(0,0,0,0.65);
  --h1: #F0E4FF; --h2: #F8A800; --h3: #F47820;
  --sb-bg: #080512; --sb-bg-header: #05030D;
  --sb-border: rgba(202,29,114,0.22); --sb-text: #A882CC;
  --sb-text-muted: #4A2E68; --sb-section: #CA1D72;
  --sb-hover: rgba(202,29,114,0.09); --sb-active-bg: rgba(202,29,114,0.20);
  --sb-active-bar: #CA1D72; --sb-active-text: #F0E4FF;
  --tag-bg: rgba(248,168,0,0.12); --tag-text: #F8A800;
  --tag-border: rgba(248,168,0,0.30);
  --th-bg: #1A1228; --th-text: #F8A800;
  --code-color: #F8A800;
  --pre-border-left-color: #F8A800;
  --tr-even-bg: rgba(248,168,0,0.06);
  --blockquote-bg: rgba(248,168,0,0.08);
  --page-section-color: #F47820;
  --fc-label-a-bg: #2A1840;
  --fc-a-bg: rgba(248,168,0,0.06);
  --tm-a-bg: rgba(248,168,0,0.06);
}
"""

THEMES = [
    {"id": "featurespace-light", "label": "Featurespace Light", "css": FEATURESPACE_LIGHT},
    {"id": "featurespace-dark",  "label": "Featurespace Dark",  "css": FEATURESPACE_DARK},
]
