from .default import THEMES as _DEFAULT_THEMES
from .catppuccin import THEMES as _CATPPUCCIN_THEMES
from .featurespace import THEMES as _FEATURESPACE_THEMES

THEMES = _DEFAULT_THEMES + _CATPPUCCIN_THEMES + _FEATURESPACE_THEMES
THEMES_CSS = "\n".join(t["css"] for t in THEMES)
