#!/usr/bin/env python3
"""
Generate the Racing Green theme from the original Ruby Sea theme.

This generator preserves Ruby Sea's role placement and contrast relationships,
but remaps the palette into Racing Green hue families. The editor background is
anchored to a fixed green while the remaining roles are derived mathematically
from Ruby Sea's original contrast model.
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
TARGET_THEME = ROOT / "themes" / "color-sea-racing-green.json"
HEX_RE = re.compile(r"^#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?$")
TRAILING_COMMA_RE = re.compile(r",(\s*[}\]])")


REFERENCE_ROLES = {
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
    role: None for role in REFERENCE_ROLES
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


ACTIVE_CONTRASTS = dict(REFERENCE_CONTRASTS)
ACTIVE_CONTRASTS.update(
    {
        "fg_muted": REFERENCE_CONTRASTS["fg_muted"] * 1.12,
        "fg_main": REFERENCE_CONTRASTS["fg_main"] * 1.50,
        "fg_bright": REFERENCE_CONTRASTS["fg_bright"] * 1.18,
        "accent_red": REFERENCE_CONTRASTS["accent_red"] * 1.05,
        "accent_error": REFERENCE_CONTRASTS["accent_error"] * 1.05,
        "accent_warm": REFERENCE_CONTRASTS["accent_warm"] * 1.15,
        "accent_yellow": REFERENCE_CONTRASTS["accent_yellow"] * 0.90,
    }
)


DEFAULTS = {
    "name": "Color Sea Racing Green",
    "surface_editor": "#07231e",
    "surface_deep_seed": "#041815",
    "surface_mid_seed": "#115342",
    "accent_red_seed": "#e54034",
    "accent_yellow_seed": "#eeb729",
    "accent_info_seed": "#2dbc8b",
    "accent_added_seed": "#8ee6c5",
    "neutral_saturation_cap": 0.20,
    "accent_saturation_boost": 2.12,
}


REWRITE_BASES = {
    "#0e1b2a": "surface_deep",
    "#122236": "surface_editor",
    "#214b78": "surface_mid",
    "#6592b3": "fg_muted",
    "#a2aabc": "fg_main",
    "#c5d3e0": "fg_bright",
    "#ff4c5a": "accent_red",
    "#ff2d3b": "accent_error",
    "#ff6b57": "accent_warm",
    "#ffd580": "accent_yellow",
    "#3da5f6": "accent_info",
    "#62c6ff": "accent_added",
    "#00030f": "shadow",
    "#444a5e": "ansi_bright_black",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate the Racing Green theme from the original Ruby Sea theme.",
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
        help=f"Generated Racing Green theme path. Defaults to {TARGET_THEME}.",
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
        help=f"Deep surface hue seed. Defaults to {DEFAULTS['surface_deep_seed']}.",
    )
    parser.add_argument(
        "--surface-mid-seed",
        default=DEFAULTS["surface_mid_seed"],
        help=f"Selection/widget surface hue seed. Defaults to {DEFAULTS['surface_mid_seed']}.",
    )
    parser.add_argument(
        "--accent-red-seed",
        default=DEFAULTS["accent_red_seed"],
        help=f"Primary red accent seed. Defaults to {DEFAULTS['accent_red_seed']}.",
    )
    parser.add_argument(
        "--accent-yellow-seed",
        default=DEFAULTS["accent_yellow_seed"],
        help=f"Yellow accent seed. Defaults to {DEFAULTS['accent_yellow_seed']}.",
    )
    parser.add_argument(
        "--accent-info-seed",
        default=DEFAULTS["accent_info_seed"],
        help=f"Info/parameter teal seed. Defaults to {DEFAULTS['accent_info_seed']}.",
    )
    parser.add_argument(
        "--accent-added-seed",
        default=DEFAULTS["accent_added_seed"],
        help=f"Added/string mint seed. Defaults to {DEFAULTS['accent_added_seed']}.",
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
            "Saturation multiplier for red/yellow accent seeds. "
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


def split_hex(value: str) -> tuple[str, str]:
    match = HEX_RE.fullmatch(value.strip())
    if not match:
        raise ValueError(f"Expected a hex color like #RRGGBB or #RRGGBBAA, got: {value}")
    alpha = match.group(2) or ""
    return f"#{match.group(1).lower()}", alpha.lower()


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
    reference_editor_hue, reference_editor_saturation, _ = hex_to_hsl(REFERENCE_ROLES["surface_editor"])
    reference_hue, reference_saturation, _ = hex_to_hsl(REFERENCE_ROLES[reference_role])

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


def derive_from_reference_shift(
    background_hex: str,
    anchor_seed_hex: str,
    reference_anchor_role: str,
    reference_target_role: str,
    target_contrast: float,
    lighter_than_background: bool = True,
    hue_shift_limit: float | None = None,
) -> str:
    anchor_hue, anchor_saturation, _ = hex_to_hsl(anchor_seed_hex)
    reference_anchor_hue, reference_anchor_saturation, _ = hex_to_hsl(REFERENCE_ROLES[reference_anchor_role])
    reference_target_hue, reference_target_saturation, _ = hex_to_hsl(REFERENCE_ROLES[reference_target_role])

    hue_shift = signed_hue_delta(reference_anchor_hue, reference_target_hue)
    if hue_shift_limit is not None:
        hue_shift = clamp(hue_shift, -hue_shift_limit, hue_shift_limit)
    hue = anchor_hue + hue_shift

    saturation_scale = reference_target_saturation / max(reference_anchor_saturation, 1e-9)
    saturation = clamp(anchor_saturation * saturation_scale, 0.0, 1.0)
    return solve_lightness_for_contrast(background_hex, hue, saturation, target_contrast, lighter_than_background)


def derive_cool_family(
    background_hex: str,
    seed_hex: str,
    target_contrast: float,
) -> str:
    hue, saturation, _ = hex_to_hsl(seed_hex)
    best_hex = solve_lightness_for_contrast(background_hex, hue, saturation, target_contrast, True)
    best_error = abs(contrast_ratio(background_hex, best_hex) - target_contrast)

    # Allow a slight drift toward cyan only if it improves the fit.
    for step in range(1, 17):
        candidate_hue = hue + (8.0 * step / 16.0)
        candidate = solve_lightness_for_contrast(background_hex, candidate_hue, saturation, target_contrast, True)
        contrast_error = abs(contrast_ratio(background_hex, candidate) - target_contrast)
        total_cost = contrast_error + (step / 16.0) * 0.02
        best_cost = best_error
        if total_cost < best_cost:
            best_hex = candidate
            best_error = contrast_error

    return best_hex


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

    palette["accent_red"] = derive_from_seed(
        surface_editor,
        normalize_hex(args.accent_red_seed),
        ACTIVE_CONTRASTS["accent_red"],
        args.accent_saturation_boost,
    )
    palette["accent_error"] = derive_from_reference_shift(
        surface_editor,
        palette["accent_red"],
        "accent_red",
        "accent_error",
        ACTIVE_CONTRASTS["accent_error"],
    )
    palette["accent_warm"] = derive_from_reference_shift(
        surface_editor,
        palette["accent_red"],
        "accent_red",
        "accent_warm",
        ACTIVE_CONTRASTS["accent_warm"],
    )
    palette["accent_yellow"] = derive_from_seed(
        surface_editor,
        normalize_hex(args.accent_yellow_seed),
        ACTIVE_CONTRASTS["accent_yellow"],
        args.accent_saturation_boost,
    )
    palette["accent_info"] = derive_cool_family(
        surface_editor,
        normalize_hex(args.accent_info_seed),
        ACTIVE_CONTRASTS["accent_info"],
    )
    palette["accent_added"] = derive_cool_family(
        surface_editor,
        normalize_hex(args.accent_added_seed),
        ACTIVE_CONTRASTS["accent_added"],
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
    color_map = {base: palette[role] for base, role in REWRITE_BASES.items()}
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

    theme["name"] = name
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(theme, indent=2) + "\n")
    return theme


def print_palette_report(palette: dict[str, str]) -> None:
    editor = palette["surface_editor"]
    ordered_roles = [
        "surface_deep",
        "surface_editor",
        "surface_mid",
        "fg_muted",
        "fg_main",
        "fg_bright",
        "accent_red",
        "accent_error",
        "accent_warm",
        "accent_yellow",
        "accent_info",
        "accent_added",
        "shadow",
        "ansi_bright_black",
    ]

    print("Derived palette:")
    for role in ordered_roles:
        print(f"  {role:18s} {palette[role]}")

    print("\nContrast report (vs surface_editor):")
    for role in ordered_roles:
        if role == "surface_editor":
            continue
        actual = contrast_ratio(editor, palette[role])
        target = ACTIVE_CONTRASTS[role]
        delta = actual - target
        print(f"  {role:18s} actual={actual:6.3f} target={target:6.3f} delta={delta:+6.3f}")


def main() -> int:
    args = parse_args()

    try:
        # Validate upfront so failures happen before generation.
        load_jsonc(args.source)
        palette = build_palette(args)
        theme = build_theme(args.source, args.output, args.name, palette)
        colors = theme.get("colors", {})

        print(f"Reading Ruby Sea base template: {args.source}")
        print(f"Wrote Racing Green theme: {args.output}")
        print(f"Theme name: {args.name}")
        print_palette_report(palette)
        print("\nKey colors:")
        print(f"  sideBar.background        {colors['sideBar.background']}")
        print(f"  editor.background         {colors['editor.background']}")
        print(f"  editor.selectionBackground {colors['editor.selectionBackground']}")
        print(f"  editor.foreground         {colors['editor.foreground']}")
        print(f"  editorWarning.foreground  {colors['editorWarning.foreground']}")
        print(f"  editorInfo.foreground     {colors['editorInfo.foreground']}")
        return 0
    except Exception as exc:  # pragma: no cover - command-line error path
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
