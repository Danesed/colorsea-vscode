#!/usr/bin/env python3
"""
Generate the Colorful Daybreak theme from the original Ruby Sea theme.

This generator keeps the Ruby Sea / Racing Green philosophy: restrained
surface layering, a neutral text ladder derived from the editor background, and
 vivid accents carrying most of the expressive contrast. Daybreak maps those
roles onto a deep indigo workbench with amber, orange, cayenne, and softened
violet accent families.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE_THEME = ROOT / "ruby_sea_original" / "rubysea-color-theme.json"
TARGET_THEME = ROOT / "themes" / "color-sea-daybreak.json"
HEX_RE = re.compile(r"^#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?$")
TRAILING_COMMA_RE = re.compile(r",(\s*[}\]])")


REFERENCE_SOURCE_ROLES = {
    "surface_deep": "#0e1b2a",
    "surface_editor": "#122236",
    "surface_mid": "#214b78",
    "fg_muted": "#6592b3",
    "fg_main": "#a2aabc",
    "fg_bright": "#c5d3e0",
    "accent_red": "#ff4c5a",
    "accent_error": "#ff2d3b",
    "accent_warm": "#ff6b57",
    "accent_yellow": "#ffd580",
    "accent_info": "#3da5f6",
    "accent_added": "#62c6ff",
    "shadow": "#00030f",
    "ansi_bright_black": "#444a5e",
}


REFERENCE_CONTRASTS = {
    role: None for role in REFERENCE_SOURCE_ROLES
}
REFERENCE_CONTRASTS.update(
    {
        "surface_deep": 1.082,
        "surface_mid": 1.791,
        "fg_muted": 4.829,
        "fg_main": 6.891,
        "fg_bright": 10.528,
        "accent_red": 4.919,
        "accent_error": 4.351,
        "accent_warm": 5.729,
        "accent_yellow": 11.532,
        "accent_info": 6.049,
        "accent_added": 8.442,
        "shadow": 1.282,
        "ansi_bright_black": 1.825,
    }
)


SEMANTIC_ROLE_ORDER = [
    "surface_deep",
    "surface_editor",
    "surface_mid",
    "fg_muted",
    "fg_main",
    "fg_bright",
    "accent_primary",
    "accent_warning",
    "accent_danger",
    "accent_hot",
    "accent_system",
    "accent_added",
    "shadow",
    "ansi_bright_black",
]


SOURCE_BASE_TO_SEMANTIC_ROLE = {
    "#0e1b2a": "surface_deep",
    "#122236": "surface_editor",
    "#214b78": "surface_mid",
    "#6592b3": "fg_muted",
    "#a2aabc": "fg_main",
    "#c5d3e0": "fg_bright",
    "#ff4c5a": "accent_primary",
    "#ff2d3b": "accent_danger",
    "#ff6b57": "accent_hot",
    "#ffd580": "accent_warning",
    "#3da5f6": "accent_system",
    "#62c6ff": "accent_added",
    "#00030f": "shadow",
    "#444a5e": "ansi_bright_black",
}


ACTIVE_CONTRASTS = {
    "surface_deep": REFERENCE_CONTRASTS["surface_deep"],
    "surface_mid": 1.66,
    "fg_muted": REFERENCE_CONTRASTS["fg_muted"] * 1.05,
    "fg_main": REFERENCE_CONTRASTS["fg_main"] * 1.12,
    "fg_bright": REFERENCE_CONTRASTS["fg_bright"] * 1.08,
    "accent_primary": REFERENCE_CONTRASTS["accent_red"],
    "accent_warning": 9.2,
    "accent_danger": REFERENCE_CONTRASTS["accent_error"],
    "accent_hot": REFERENCE_CONTRASTS["accent_warm"],
    "accent_system": 5.2,
    "accent_added": 6.8,
    "shadow": REFERENCE_CONTRASTS["shadow"],
    "ansi_bright_black": REFERENCE_CONTRASTS["ansi_bright_black"],
}


DEFAULTS = {
    "name": "Colorful Daybreak",
    "surface_editor": "#292453",
    "surface_deep_seed": "#261f58",
    "surface_mid_seed": "#595ebc",
    "accent_primary_seed": "#f7b801",
    "accent_warning_seed": "#f7b801",
    "accent_danger_seed": "#f35b04",
    "accent_hot_seed": "#f18701",
    "accent_system_seed": "#7678ed",
    "accent_added_seed": "#7678ed",
    "neutral_saturation_cap": 0.16,
    "accent_saturation_boost": 1.05,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate the Colorful Daybreak theme from the original Ruby Sea theme.",
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=SOURCE_THEME,
        help=f"Ruby Sea source theme JSONC. Defaults to {SOURCE_THEME}.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=TARGET_THEME,
        help=f"Generated Daybreak theme path. Defaults to {TARGET_THEME}.",
    )
    parser.add_argument(
        "--name",
        default=DEFAULTS["name"],
        help=f"Output theme name. Defaults to {DEFAULTS['name']}.",
    )
    parser.add_argument(
        "--surface-editor",
        default=DEFAULTS["surface_editor"],
        help=f"Editor background anchor. Defaults to {DEFAULTS['surface_editor']}.",
    )
    parser.add_argument(
        "--surface-deep-seed",
        default=DEFAULTS["surface_deep_seed"],
        help=f"Deep indigo surface seed. Defaults to {DEFAULTS['surface_deep_seed']}.",
    )
    parser.add_argument(
        "--surface-mid-seed",
        default=DEFAULTS["surface_mid_seed"],
        help=f"Selection/widget violet seed. Defaults to {DEFAULTS['surface_mid_seed']}.",
    )
    parser.add_argument(
        "--accent-primary-seed",
        default=DEFAULTS["accent_primary_seed"],
        help=f"Primary amber accent seed. Defaults to {DEFAULTS['accent_primary_seed']}.",
    )
    parser.add_argument(
        "--accent-warning-seed",
        default=DEFAULTS["accent_warning_seed"],
        help=f"Warning/function gold seed. Defaults to {DEFAULTS['accent_warning_seed']}.",
    )
    parser.add_argument(
        "--accent-danger-seed",
        default=DEFAULTS["accent_danger_seed"],
        help=f"Danger cayenne seed. Defaults to {DEFAULTS['accent_danger_seed']}.",
    )
    parser.add_argument(
        "--accent-hot-seed",
        default=DEFAULTS["accent_hot_seed"],
        help=f"Hot orange seed. Defaults to {DEFAULTS['accent_hot_seed']}.",
    )
    parser.add_argument(
        "--accent-system-seed",
        default=DEFAULTS["accent_system_seed"],
        help=f"Cool violet system/info seed. Defaults to {DEFAULTS['accent_system_seed']}.",
    )
    parser.add_argument(
        "--accent-added-seed",
        default=DEFAULTS["accent_added_seed"],
        help=f"Lighter violet added/string seed. Defaults to {DEFAULTS['accent_added_seed']}.",
    )
    parser.add_argument(
        "--neutral-saturation-cap",
        type=float,
        default=DEFAULTS["neutral_saturation_cap"],
        help=(
            "Upper saturation cap for derived neutral text. "
            f"Defaults to {DEFAULTS['neutral_saturation_cap']}."
        ),
    )
    parser.add_argument(
        "--accent-saturation-boost",
        type=float,
        default=DEFAULTS["accent_saturation_boost"],
        help=(
            "Saturation multiplier for accent seeds. "
            f"Defaults to {DEFAULTS['accent_saturation_boost']}."
        ),
    )
    return parser.parse_args()


def clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


def normalize_hex(value: str) -> str:
    match = HEX_RE.fullmatch(value.strip())
    if not match:
        raise ValueError(f"Expected a hex color like #RRGGBB or #RRGGBBAA, got: {value}")
    return f"#{match.group(1).lower()}"


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    base = normalize_hex(value)
    return tuple(int(base[index : index + 2], 16) for index in (1, 3, 5))


def rgb_to_hex(red: float, green: float, blue: float) -> str:
    return "#{:02x}{:02x}{:02x}".format(int(round(red)), int(round(green)), int(round(blue)))


def hex_to_hsl(value: str) -> tuple[float, float, float]:
    red, green, blue = [channel / 255.0 for channel in hex_to_rgb(value)]
    hue, lightness, saturation = colorsys.rgb_to_hls(red, green, blue)
    return hue * 360.0, saturation, lightness


def hsl_to_hex(hue: float, saturation: float, lightness: float) -> str:
    red, green, blue = colorsys.hls_to_rgb(
        (hue % 360.0) / 360.0,
        clamp(lightness, 0.0, 1.0),
        clamp(saturation, 0.0, 1.0),
    )
    return rgb_to_hex(red * 255.0, green * 255.0, blue * 255.0)


def signed_hue_delta(start: float, end: float) -> float:
    return (end - start + 540.0) % 360.0 - 180.0


def contrast_ratio(color_a: str, color_b: str) -> float:
    def channel_to_linear(channel: int) -> float:
        value = channel / 255.0
        if value <= 0.04045:
            return value / 12.92
        return ((value + 0.055) / 1.055) ** 2.4

    red_a, green_a, blue_a = hex_to_rgb(color_a)
    red_b, green_b, blue_b = hex_to_rgb(color_b)

    luminance_a = (
        0.2126 * channel_to_linear(red_a)
        + 0.7152 * channel_to_linear(green_a)
        + 0.0722 * channel_to_linear(blue_a)
    )
    luminance_b = (
        0.2126 * channel_to_linear(red_b)
        + 0.7152 * channel_to_linear(green_b)
        + 0.0722 * channel_to_linear(blue_b)
    )

    lighter = max(luminance_a, luminance_b)
    darker = min(luminance_a, luminance_b)
    return (lighter + 0.05) / (darker + 0.05)


def sanitize_jsonc(text: str) -> str:
    result: list[str] = []
    in_string = False
    escaped = False
    index = 0
    while index < len(text):
        char = text[index]
        if in_string:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            index += 1
            continue

        if char == '"':
            in_string = True
            result.append(char)
            index += 1
            continue

        if char == "/" and index + 1 < len(text) and text[index + 1] == "/":
            index += 2
            while index < len(text) and text[index] not in "\r\n":
                index += 1
            continue

        result.append(char)
        index += 1

    return TRAILING_COMMA_RE.sub(r"\1", "".join(result))


def load_source_text(path: Path) -> str:
    return path.read_text()


def load_jsonc(path: Path) -> dict:
    data = json.loads(sanitize_jsonc(load_source_text(path)))
    if not isinstance(data, dict):
        raise ValueError("Theme root must be a JSON object.")
    return data


def solve_lightness_for_contrast(
    background_hex: str,
    hue: float,
    saturation: float,
    target_contrast: float,
    lighter_than_background: bool,
) -> str:
    _, _, background_lightness = hex_to_hsl(background_hex)
    lower = background_lightness if lighter_than_background else 0.0
    upper = 1.0 if lighter_than_background else background_lightness

    best_hex = hsl_to_hex(hue, saturation, lower if lighter_than_background else upper)
    best_error = abs(contrast_ratio(background_hex, best_hex) - target_contrast)

    for step in range(2001):
        ratio = step / 2000.0
        lightness = lower + (upper - lower) * ratio
        candidate = hsl_to_hex(hue, saturation, lightness)
        error = abs(contrast_ratio(background_hex, candidate) - target_contrast)
        if error < best_error:
            best_error = error
            best_hex = candidate

    return best_hex


def derive_surface(
    background_hex: str,
    seed_hex: str,
    target_contrast: float,
    lighter_than_background: bool,
) -> str:
    hue, saturation, _ = hex_to_hsl(seed_hex)
    return solve_lightness_for_contrast(background_hex, hue, saturation, target_contrast, lighter_than_background)


def derive_neutral(
    background_hex: str,
    reference_role: str,
    target_contrast: float,
    saturation_cap: float,
) -> str:
    editor_hue, editor_saturation, _ = hex_to_hsl(background_hex)
    reference_editor_hue, reference_editor_saturation, _ = hex_to_hsl(REFERENCE_SOURCE_ROLES["surface_editor"])
    reference_hue, reference_saturation, _ = hex_to_hsl(REFERENCE_SOURCE_ROLES[reference_role])

    hue = editor_hue + signed_hue_delta(reference_editor_hue, reference_hue)
    saturation_scale = reference_saturation / max(reference_editor_saturation, 1e-9)
    saturation = clamp(editor_saturation * saturation_scale, 0.03, saturation_cap)
    return solve_lightness_for_contrast(background_hex, hue, saturation, target_contrast, True)


def derive_from_seed(
    background_hex: str,
    seed_hex: str,
    target_contrast: float,
    saturation_boost: float = 1.0,
    lighter_than_background: bool = True,
) -> str:
    hue, saturation, _ = hex_to_hsl(seed_hex)
    saturation = clamp(saturation * saturation_boost, 0.0, 1.0)
    return solve_lightness_for_contrast(background_hex, hue, saturation, target_contrast, lighter_than_background)


def build_palette(args: argparse.Namespace) -> dict[str, str]:
    palette: dict[str, str] = {
        "surface_editor": normalize_hex(args.surface_editor),
    }
    surface_editor = palette["surface_editor"]

    palette["surface_deep"] = derive_surface(
        surface_editor,
        normalize_hex(args.surface_deep_seed),
        ACTIVE_CONTRASTS["surface_deep"],
        lighter_than_background=False,
    )
    palette["surface_mid"] = derive_surface(
        surface_editor,
        normalize_hex(args.surface_mid_seed),
        ACTIVE_CONTRASTS["surface_mid"],
        lighter_than_background=True,
    )

    palette["fg_muted"] = derive_neutral(
        surface_editor,
        "fg_muted",
        ACTIVE_CONTRASTS["fg_muted"],
        args.neutral_saturation_cap,
    )
    palette["fg_main"] = derive_neutral(
        surface_editor,
        "fg_main",
        ACTIVE_CONTRASTS["fg_main"],
        args.neutral_saturation_cap,
    )
    palette["fg_bright"] = derive_neutral(
        surface_editor,
        "fg_bright",
        ACTIVE_CONTRASTS["fg_bright"],
        args.neutral_saturation_cap,
    )

    saturation_boost = args.accent_saturation_boost
    palette["accent_primary"] = derive_from_seed(
        surface_editor,
        normalize_hex(args.accent_primary_seed),
        ACTIVE_CONTRASTS["accent_primary"],
        saturation_boost,
    )
    palette["accent_warning"] = derive_from_seed(
        surface_editor,
        normalize_hex(args.accent_warning_seed),
        ACTIVE_CONTRASTS["accent_warning"],
        saturation_boost,
    )
    palette["accent_danger"] = derive_from_seed(
        surface_editor,
        normalize_hex(args.accent_danger_seed),
        ACTIVE_CONTRASTS["accent_danger"],
        saturation_boost,
    )
    palette["accent_hot"] = derive_from_seed(
        surface_editor,
        normalize_hex(args.accent_hot_seed),
        ACTIVE_CONTRASTS["accent_hot"],
        saturation_boost,
    )
    palette["accent_system"] = derive_from_seed(
        surface_editor,
        normalize_hex(args.accent_system_seed),
        ACTIVE_CONTRASTS["accent_system"],
        saturation_boost,
    )
    palette["accent_added"] = derive_from_seed(
        surface_editor,
        normalize_hex(args.accent_added_seed),
        ACTIVE_CONTRASTS["accent_added"],
        saturation_boost,
    )

    palette["shadow"] = derive_surface(
        surface_editor,
        palette["surface_deep"],
        ACTIVE_CONTRASTS["shadow"],
        lighter_than_background=False,
    )
    palette["ansi_bright_black"] = derive_neutral(
        surface_editor,
        "ansi_bright_black",
        ACTIVE_CONTRASTS["ansi_bright_black"],
        args.neutral_saturation_cap,
    )

    return palette


def replace_palette(source_text: str, palette: dict[str, str]) -> str:
    themed = source_text
    color_map = {base: palette[role] for base, role in SOURCE_BASE_TO_SEMANTIC_ROLE.items()}
    for source, target in sorted(color_map.items(), key=lambda item: len(item[0]), reverse=True):
        pattern = re.compile(
            re.escape(source.lower()) + r'([0-9a-fA-F]{0,2})(?=["\s,}\]])',
            re.IGNORECASE,
        )
        themed = pattern.sub(lambda match: target + match.group(1).lower(), themed)
    return themed


def build_theme(source_path: Path, output_path: Path, name: str, palette: dict[str, str]) -> dict:
    source_text = load_source_text(source_path)
    themed_text = replace_palette(source_text, palette)
    theme = json.loads(sanitize_jsonc(themed_text))
    if not isinstance(theme, dict):
        raise ValueError("Theme root must be a JSON object.")

    token_colors = theme.get("tokenColors")
    if isinstance(token_colors, list):
        token_colors.append(
            {
                "name": "Daybreak Keyword Override",
                "scope": [
                    "keyword",
                    "storage.type",
                    "storage.modifier",
                ],
                "settings": {
                    "foreground": palette["accent_hot"],
                },
            }
        )

    theme["name"] = name
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(theme, indent=2) + "\n")
    return theme


def print_palette_report(palette: dict[str, str]) -> None:
    editor = palette["surface_editor"]

    print("Derived palette:")
    for role in SEMANTIC_ROLE_ORDER:
        print(f"  {role:18s} {palette[role]}")

    print("\nContrast report (vs surface_editor):")
    for role in SEMANTIC_ROLE_ORDER:
        if role == "surface_editor":
            continue
        actual = contrast_ratio(editor, palette[role])
        target = ACTIVE_CONTRASTS[role]
        delta = actual - target
        print(f"  {role:18s} actual={actual:6.3f} target={target:6.3f} delta={delta:+6.3f}")


def main() -> int:
    args = parse_args()

    try:
        load_jsonc(args.source)
        palette = build_palette(args)
        theme = build_theme(args.source, args.output, args.name, palette)
        colors = theme.get("colors", {})

        print(f"Reading Ruby Sea base template: {args.source}")
        print(f"Wrote Daybreak theme: {args.output}")
        print(f"Theme name: {args.name}")
        print_palette_report(palette)
        print("\nKey colors:")
        print(f"  sideBar.background         {colors['sideBar.background']}")
        print(f"  editor.background          {colors['editor.background']}")
        print(f"  editor.selectionBackground {colors['editor.selectionBackground']}")
        print(f"  editor.foreground          {colors['editor.foreground']}")
        print(f"  button.background          {colors['button.background']}")
        print(f"  editorWarning.foreground   {colors['editorWarning.foreground']}")
        print(f"  editorInfo.foreground      {colors['editorInfo.foreground']}")
        return 0
    except Exception as exc:  # pragma: no cover - command-line error path
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
