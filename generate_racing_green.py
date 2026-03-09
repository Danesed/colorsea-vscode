#!/usr/bin/env python3
"""
Generate the Racing Green theme from the Ruby Sea-derived Blue theme.

This generator is intentionally separate from the shared multi-theme system.
It treats `themes/color-sea-blue.json` as the Ruby Sea role map and remaps
its color families into the Racing Green palette:

- Ruby Sea reds stay red: UI/action accents, keyword/storage scopes, cursor.
- Ruby Sea yellows stay yellow: functions, types, warnings.
- Ruby Sea deep/editor/interface blues become deep green surfaces.
- Ruby Sea info/string blues become emerald and mint accents.
"""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE_THEME = ROOT / "themes" / "color-sea-blue.json"
TARGET_THEME = ROOT / "themes" / "color-sea-racing-green.json"


SOURCE_COLORS = {
    "surface_deep": "#0f1929",
    "surface_editor": "#132035",
    "surface_mid": "#234677",
    "fg_muted": "#678db1",
    "fg_main": "#a3a9bb",
    "fg_bright": "#c6d1df",
    "find_highlight": "#d1f1ff",
    "accent_red": "#ff595e",
    "accent_error": "#ff2d3b",
    "accent_yellow": "#ffd166",
    "accent_warm": "#fb8500",
    "accent_info": "#00bbf9",
    "accent_added": "#90e0ef",
    "shadow": "#00020f",
}


TARGET_COLORS = {
    "surface_deep": "#041815", #07231e
    "surface_editor": "#07231e", #0a2a24
    "surface_mid": "#115342", #115342
    "fg_muted": "#b7c8c2",
    "fg_main": "#e6f2ee",
    "fg_bright": "#ffffff",
    "find_highlight": "#dffcf0",
    "accent_red": "#e54034",
    "accent_error": "#e54034",
    "accent_yellow": "#eeb729",
    "accent_warm": "#eeb729",
    "accent_info": "#2dbc8b", #33d19b
    "accent_added": "#8ee6c5", #8ee6c5
    "shadow": "#141414",
    "black": "#141414",
}


COLOR_MAP = {
    SOURCE_COLORS["surface_deep"]: TARGET_COLORS["surface_deep"],
    SOURCE_COLORS["surface_editor"]: TARGET_COLORS["surface_editor"],
    SOURCE_COLORS["surface_mid"]: TARGET_COLORS["surface_mid"],
    SOURCE_COLORS["fg_muted"]: TARGET_COLORS["fg_muted"],
    SOURCE_COLORS["fg_main"]: TARGET_COLORS["fg_main"],
    SOURCE_COLORS["fg_bright"]: TARGET_COLORS["fg_bright"],
    SOURCE_COLORS["find_highlight"]: TARGET_COLORS["find_highlight"],
    SOURCE_COLORS["accent_red"]: TARGET_COLORS["accent_red"],
    SOURCE_COLORS["accent_error"]: TARGET_COLORS["accent_error"],
    SOURCE_COLORS["accent_yellow"]: TARGET_COLORS["accent_yellow"],
    SOURCE_COLORS["accent_warm"]: TARGET_COLORS["accent_warm"],
    SOURCE_COLORS["accent_info"]: TARGET_COLORS["accent_info"],
    SOURCE_COLORS["accent_added"]: TARGET_COLORS["accent_added"],
    SOURCE_COLORS["shadow"]: TARGET_COLORS["shadow"],
}


BLACK_FOREGROUNDS = (
    "activityBarBadge.foreground",
    "badge.foreground",
    "button.foreground",
    "extensionButton.prominentForeground",
)


def replace_palette(source_text: str) -> str:
    themed = source_text
    for source, target in sorted(COLOR_MAP.items(), key=lambda item: len(item[0]), reverse=True):
        pattern = re.compile(
            re.escape(source.lower()) + r"([0-9a-fA-F]{0,2})(?=[\"\\s,}])",
            re.IGNORECASE,
        )
        themed = pattern.sub(lambda match: target.lower() + match.group(1).lower(), themed)
    return themed


def main() -> None:
    print(f"Reading Color Sea base template: {SOURCE_THEME}")
    source_text = SOURCE_THEME.read_text()
    themed_text = replace_palette(source_text)
    theme = json.loads(themed_text)

    theme["name"] = "Color Sea Racing Green"

    colors = theme.get("colors", {})
    for color_key in BLACK_FOREGROUNDS:
        colors[color_key] = TARGET_COLORS["black"]
    theme["colors"] = colors

    TARGET_THEME.write_text(json.dumps(theme, indent=2) + "\n")

    print(f"Wrote Racing Green theme: {TARGET_THEME}")
    print("Key colors:")
    print(f"  sideBar.background        {colors['sideBar.background']}")
    print(f"  editor.background         {colors['editor.background']}")
    print(f"  editor.selectionBackground {colors['editor.selectionBackground']}")
    print(f"  button.background         {colors['button.background']}")
    print(f"  editorInfo.foreground     {colors['editorInfo.foreground']}")


if __name__ == "__main__":
    main()
