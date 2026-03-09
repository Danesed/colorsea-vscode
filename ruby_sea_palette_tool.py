#!/usr/bin/env python3
"""
Catalog Ruby Sea color roles and generate a new theme by swapping them.

The repo does not include the upstream `rubysea-vscode` theme JSON directly,
so this tool defaults to `themes/color-sea-blue.json`, which preserves the
Ruby Sea role layout locally. You can point `--source` at another theme file
if you want to use the exact upstream JSON later.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DEFAULT_SOURCE = ROOT / "themes" / "color-sea-blue.json"
HEX_RE = re.compile(r"^#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?$")


CATALOG = {
    "surface_deep": {
        "value": "#0f1929",
        "description": "Deep workbench blue used on sidebar, tabs, panels, status bar.",
    },
    "surface_editor": {
        "value": "#132035",
        "description": "Editor background blue used for the text editor and active panes.",
    },
    "surface_mid": {
        "value": "#234677",
        "description": "Selection/widget blue used for dropdowns, hovers, and editor selection.",
    },
    "fg_muted": {
        "value": "#678db1",
        "description": "Muted interface blue-gray used for chrome, line numbers, and placeholders.",
    },
    "fg_main": {
        "value": "#a3a9bb",
        "description": "Main neutral editor text used for default code foreground.",
    },
    "fg_bright": {
        "value": "#c6d1df",
        "description": "Bright neutral text used for selected UI text and high-emphasis labels.",
    },
    "find_highlight": {
        "value": "#d1f1ff",
        "description": "Very light blue used for bracket and find highlights.",
    },
    "accent_red": {
        "value": "#ff595e",
        "description": "Primary red accent used for UI emphasis, keywords, cursor, and active borders.",
    },
    "accent_error": {
        "value": "#ff2d3b",
        "description": "Error red used for problems, deletions, and invalid states.",
    },
    "accent_yellow": {
        "value": "#ffd166",
        "description": "Yellow used for functions, types, and warning states.",
    },
    "accent_warm": {
        "value": "#fb8500",
        "description": "Warm orange used for operators, attributes, and regex-oriented scopes.",
    },
    "accent_info": {
        "value": "#00bbf9",
        "description": "Editor info blue used for parameters, properties, modified lines, and info states.",
    },
    "accent_added": {
        "value": "#90e0ef",
        "description": "Light blue used for strings, inserted content, and added/untracked states.",
    },
    "shadow": {
        "value": "#00020f",
        "description": "Near-black shadow used for widget and scrollbar shadows.",
    },
    "ansi_bright_black": {
        "value": "#45495d",
        "description": "Muted dark terminal black used for terminal.ansiBrightBlack.",
    },
}


DERIVATION_RULES = {
    "surface_deep": {"anchor": "surface_editor", "saturation_mode": "scale", "lightness_mode": "delta"},
    "surface_mid": {"anchor": "surface_editor", "saturation_mode": "scale", "lightness_mode": "delta"},
    "fg_muted": {"anchor": "surface_editor", "saturation_mode": "scale", "lightness_mode": "target"},
    "fg_main": {"anchor": "surface_editor", "saturation_mode": "scale", "lightness_mode": "target"},
    "fg_bright": {"anchor": "surface_editor", "saturation_mode": "scale", "lightness_mode": "target"},
    "accent_error": {"anchor": "accent_red", "saturation_mode": "scale", "lightness_mode": "delta"},
    "accent_warm": {"anchor": "accent_yellow", "saturation_mode": "scale", "lightness_mode": "delta"},
    "accent_added": {"anchor": "accent_info", "saturation_mode": "scale", "lightness_mode": "delta"},
    "find_highlight": {"anchor": "accent_added", "saturation_mode": "scale", "lightness_mode": "delta"},
    "shadow": {"anchor": "surface_deep", "saturation_mode": "scale", "lightness_mode": "delta"},
    "ansi_bright_black": {"anchor": "fg_main", "saturation_mode": "scale", "lightness_mode": "delta"},
}


REQUIRED_DERIVED_INPUTS = (
    "surface_editor",
    "accent_red",
    "accent_yellow",
    "accent_info",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Catalog Ruby Sea colors and generate a swapped theme.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    catalog_parser = subparsers.add_parser(
        "catalog",
        help="Print the Ruby Sea catalog with occurrence counts and paths.",
    )
    catalog_parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help=f"Theme JSON to inspect. Defaults to {DEFAULT_SOURCE}.",
    )
    catalog_parser.add_argument(
        "--show-uncatalogued",
        action="store_true",
        help="Also print colors that exist in the source but are not in the built-in catalog.",
    )

    model_parser = subparsers.add_parser(
        "model",
        help="Print the learned HSL relationships between the Ruby Sea palette roles.",
    )
    model_parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help=f"Theme JSON to inspect. Defaults to {DEFAULT_SOURCE}.",
    )

    generate_parser = subparsers.add_parser(
        "generate",
        help="Generate a new theme JSON by swapping catalog colors.",
    )
    generate_parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help=f"Theme JSON to transform. Defaults to {DEFAULT_SOURCE}.",
    )
    generate_parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Output JSON file path for the generated theme.",
    )
    generate_parser.add_argument(
        "--name",
        help="Optional theme name override.",
    )
    generate_parser.add_argument(
        "--swap",
        action="append",
        default=[],
        metavar="ROLE=#RRGGBB",
        help=(
            "Swap a catalog role or raw source hex. "
            "Example: --swap accent_red=#E54034 --swap surface_editor=#0A2A24"
        ),
    )

    derived_parser = subparsers.add_parser(
        "generate-derived",
        help="Generate a theme by providing core palette anchors and deriving the rest from the Blue theme model.",
    )
    derived_parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help=f"Theme JSON to transform. Defaults to {DEFAULT_SOURCE}.",
    )
    derived_parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Output JSON file path for the generated theme.",
    )
    derived_parser.add_argument(
        "--name",
        help="Optional theme name override.",
    )
    for role, meta in CATALOG.items():
        derived_parser.add_argument(
            f"--{role.replace('_', '-')}",
            dest=role,
            help=f"{role} base hex. {meta['description']}",
        )

    return parser.parse_args()


def normalize_base_hex(value: str) -> str:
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
    base = normalize_base_hex(value)
    return tuple(int(base[index : index + 2], 16) for index in (1, 3, 5))


def rgb_to_hex(red: float, green: float, blue: float) -> str:
    return "#{:02x}{:02x}{:02x}".format(int(round(red)), int(round(green)), int(round(blue)))


def hex_to_hsl(value: str) -> tuple[float, float, float]:
    red, green, blue = [channel / 255.0 for channel in hex_to_rgb(value)]
    hue, lightness, saturation = colorsys.rgb_to_hls(red, green, blue)
    return hue * 360.0, saturation * 100.0, lightness * 100.0


def hsl_to_hex(hue: float, saturation: float, lightness: float) -> str:
    red, green, blue = colorsys.hls_to_rgb(
        (hue % 360.0) / 360.0,
        clamp(lightness, 0.0, 100.0) / 100.0,
        clamp(saturation, 0.0, 100.0) / 100.0,
    )
    return rgb_to_hex(red * 255.0, green * 255.0, blue * 255.0)


def clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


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


def apply_reference_relationship(
    anchor_hex: str,
    reference_anchor_hex: str,
    reference_target_hex: str,
    saturation_mode: str,
    lightness_mode: str,
) -> str:
    anchor_hue, anchor_saturation, anchor_lightness = hex_to_hsl(anchor_hex)
    reference_anchor_hue, reference_anchor_saturation, reference_anchor_lightness = hex_to_hsl(reference_anchor_hex)
    reference_target_hue, reference_target_saturation, reference_target_lightness = hex_to_hsl(reference_target_hex)

    if saturation_mode == "scale":
        saturation = anchor_saturation * (reference_target_saturation / max(reference_anchor_saturation, 1e-9))
    elif saturation_mode == "delta":
        saturation = anchor_saturation + (reference_target_saturation - reference_anchor_saturation)
    else:
        raise ValueError(f"Unsupported saturation mode: {saturation_mode}")

    if lightness_mode == "target":
        lightness = reference_target_lightness
    elif lightness_mode == "delta":
        lightness = anchor_lightness + (reference_target_lightness - reference_anchor_lightness)
    else:
        raise ValueError(f"Unsupported lightness mode: {lightness_mode}")

    return hsl_to_hex(
        anchor_hue + signed_hue_delta(reference_anchor_hue, reference_target_hue),
        saturation,
        lightness,
    )


def load_theme(path: Path) -> dict:
    return json.loads(path.read_text())


def collect_occurrences(node: object, path: str, occurrences: dict[str, list[dict[str, str]]]) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            next_path = f"{path}.{key}" if path else key
            collect_occurrences(value, next_path, occurrences)
        return

    if isinstance(node, list):
        for index, value in enumerate(node):
            next_path = f"{path}[{index}]"
            collect_occurrences(value, next_path, occurrences)
        return

    if isinstance(node, str) and HEX_RE.fullmatch(node.strip()):
        base, alpha = split_hex(node)
        occurrences.setdefault(base, []).append(
            {
                "path": path,
                "value": node.lower(),
                "alpha": alpha,
            }
        )


def build_occurrences(theme: dict) -> dict[str, list[dict[str, str]]]:
    occurrences: dict[str, list[dict[str, str]]] = {}
    collect_occurrences(theme, "", occurrences)
    return occurrences


def print_catalog(occurrences: dict[str, list[dict[str, str]]], show_uncatalogued: bool) -> None:
    print("Ruby Sea catalog")
    print("================")

    catalog_bases = {meta["value"]: role for role, meta in CATALOG.items()}

    for role, meta in CATALOG.items():
        base = meta["value"]
        hits = occurrences.get(base, [])
        print(f"\n{role}")
        print(f"  base color : {base}")
        print(f"  description: {meta['description']}")
        print(f"  occurrences: {len(hits)}")
        for hit in hits:
            print(f"  - {hit['path']} = {hit['value']}")

    if not show_uncatalogued:
        return

    uncatalogued = sorted(base for base in occurrences if base not in catalog_bases)
    if not uncatalogued:
        print("\nNo uncatalogued colors found.")
        return

    print("\nUncatalogued colors")
    print("-------------------")
    for base in uncatalogued:
        hits = occurrences[base]
        print(f"\n{base}")
        print(f"  occurrences: {len(hits)}")
        for hit in hits:
            print(f"  - {hit['path']} = {hit['value']}")


def print_model() -> None:
    print("Ruby Sea model")
    print("==============")

    print("\nReference HSL values")
    for role, meta in CATALOG.items():
        hue, saturation, lightness = hex_to_hsl(meta["value"])
        print(
            f"  {role:18s} {meta['value']} "
            f"H={hue:6.2f} S={saturation:6.2f} L={lightness:6.2f}"
        )

    print("\nDerived relationships")
    for role, rule in DERIVATION_RULES.items():
        anchor = rule["anchor"]
        anchor_hex = CATALOG[anchor]["value"]
        role_hex = CATALOG[role]["value"]
        anchor_hue, anchor_saturation, anchor_lightness = hex_to_hsl(anchor_hex)
        role_hue, role_saturation, role_lightness = hex_to_hsl(role_hex)
        print(
            f"  {anchor:18s} -> {role:18s} "
            f"dH={signed_hue_delta(anchor_hue, role_hue):7.2f} "
            f"dS={role_saturation - anchor_saturation:7.2f} "
            f"dL={role_lightness - anchor_lightness:7.2f} "
            f"(sat={rule['saturation_mode']}, light={rule['lightness_mode']})"
        )

    print("\nReference contrast ratios")
    print(
        "  surface_deep  vs surface_editor : "
        f"{contrast_ratio(CATALOG['surface_deep']['value'], CATALOG['surface_editor']['value']):.3f}"
    )
    print(
        "  surface_editor vs surface_mid   : "
        f"{contrast_ratio(CATALOG['surface_editor']['value'], CATALOG['surface_mid']['value']):.3f}"
    )
    print(
        "  fg_main       vs surface_editor : "
        f"{contrast_ratio(CATALOG['fg_main']['value'], CATALOG['surface_editor']['value']):.3f}"
    )
    print(
        "  accent_info   vs surface_editor : "
        f"{contrast_ratio(CATALOG['accent_info']['value'], CATALOG['surface_editor']['value']):.3f}"
    )
    print(
        "  accent_red    vs surface_editor : "
        f"{contrast_ratio(CATALOG['accent_red']['value'], CATALOG['surface_editor']['value']):.3f}"
    )

def parse_swaps(raw_swaps: list[str]) -> dict[str, str]:
    replacements: dict[str, str] = {}

    for raw_swap in raw_swaps:
        if "=" not in raw_swap:
            raise ValueError(f"Invalid --swap value: {raw_swap}. Expected ROLE=#RRGGBB.")

        key, target = raw_swap.split("=", 1)
        key = key.strip()
        target_base = normalize_base_hex(target)

        if key in CATALOG:
            source_base = CATALOG[key]["value"]
        else:
            source_base = normalize_base_hex(key)

        replacements[source_base] = target_base

    return replacements


def build_derived_palette(args: argparse.Namespace) -> dict[str, str]:
    palette: dict[str, str] = {}

    for role in CATALOG:
        raw_value = getattr(args, role, None)
        if raw_value:
            palette[role] = normalize_base_hex(raw_value)

    missing_required = [role for role in REQUIRED_DERIVED_INPUTS if role not in palette]
    if missing_required:
        raise ValueError(
            "generate-derived requires these anchors: "
            + ", ".join(f"--{role.replace('_', '-')}" for role in missing_required)
        )

    unresolved = True
    while unresolved:
        unresolved = False
        for role, rule in DERIVATION_RULES.items():
            if role in palette:
                continue
            anchor = rule["anchor"]
            if anchor not in palette:
                unresolved = True
                continue
            palette[role] = apply_reference_relationship(
                palette[anchor],
                CATALOG[anchor]["value"],
                CATALOG[role]["value"],
                rule["saturation_mode"],
                rule["lightness_mode"],
            )

    missing_roles = [role for role in CATALOG if role not in palette]
    if missing_roles:
        raise ValueError(f"Could not derive these roles: {', '.join(missing_roles)}")

    return palette


def print_derived_palette(palette: dict[str, str]) -> None:
    print("Derived palette:")
    for role in CATALOG:
        base = CATALOG[role]["value"]
        print(f"  {role:18s} {palette[role]}   (reference {base})")


def generate_derived_theme(
    source_path: Path,
    output_path: Path,
    name: str | None,
    palette: dict[str, str],
) -> None:
    replacements = {meta["value"]: palette[role] for role, meta in CATALOG.items()}
    source_theme = load_theme(source_path)
    transformed = rewrite_theme(source_theme, replacements)
    if not isinstance(transformed, dict):
        raise ValueError("Theme root must be a JSON object.")

    if name:
        transformed["name"] = name

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(transformed, indent=2) + "\n")

    print(f"Generated theme: {output_path}")
    if name:
        print(f"Theme name     : {name}")
    print_derived_palette(palette)


def rewrite_theme(node: object, replacements: dict[str, str]) -> object:
    if isinstance(node, dict):
        return {key: rewrite_theme(value, replacements) for key, value in node.items()}

    if isinstance(node, list):
        return [rewrite_theme(value, replacements) for value in node]

    if isinstance(node, str) and HEX_RE.fullmatch(node.strip()):
        base, alpha = split_hex(node)
        replacement = replacements.get(base)
        if replacement:
            return replacement + alpha
        return node.lower()

    return node


def generate_theme(source_path: Path, output_path: Path, name: str | None, raw_swaps: list[str]) -> None:
    source_theme = load_theme(source_path)
    occurrences = build_occurrences(source_theme)
    replacements = parse_swaps(raw_swaps)

    transformed = rewrite_theme(source_theme, replacements)
    if not isinstance(transformed, dict):
        raise ValueError("Theme root must be a JSON object.")

    if name:
        transformed["name"] = name

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(transformed, indent=2) + "\n")

    print(f"Generated theme: {output_path}")
    if name:
        print(f"Theme name     : {name}")
    print("Applied swaps:")
    for source_base, target_base in replacements.items():
        hits = occurrences.get(source_base, [])
        role_name = next((role for role, meta in CATALOG.items() if meta["value"] == source_base), None)
        label = role_name or source_base
        print(f"  {label}: {source_base} -> {target_base} ({len(hits)} occurrences)")


def main() -> int:
    args = parse_args()

    try:
        if args.command == "catalog":
            theme = load_theme(args.source)
            occurrences = build_occurrences(theme)
            print_catalog(occurrences, args.show_uncatalogued)
            return 0

        if args.command == "model":
            print_model()
            return 0

        if args.command == "generate":
            generate_theme(args.source, args.output, args.name, args.swap)
            return 0

        if args.command == "generate-derived":
            palette = build_derived_palette(args)
            generate_derived_theme(args.source, args.output, args.name, palette)
            return 0

        raise ValueError(f"Unsupported command: {args.command}")
    except Exception as exc:  # pragma: no cover - command-line error path
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
