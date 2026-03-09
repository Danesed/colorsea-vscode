#!/bin/sh

set -eu

# Optional: point this at an exact upstream Ruby Sea JSON if you add it later.
SOURCE=""

# Required output settings.
OUTPUT="themes/my-theme.json"
NAME="My Theme"

# Required anchors for `generate-derived`.
SURFACE_EDITOR="#0A2A24"
ACCENT_RED="#E54034"
ACCENT_YELLOW="#EEB729"
ACCENT_INFO="#33D19B"

# Optional overrides.
SURFACE_DEEP="#08211c"
SURFACE_MID=""
FG_MUTED=""
FG_MAIN=""
FG_BRIGHT=""
FIND_HIGHLIGHT=""
ACCENT_ERROR=""
ACCENT_WARM=""
ACCENT_ADDED=""
SHADOW=""
ANSI_BRIGHT_BLACK=""

set -- python3 ruby_sea_palette_tool.py generate-derived \
  --output "$OUTPUT" \
  --name "$NAME" \
  --surface-editor "$SURFACE_EDITOR" \
  --accent-red "$ACCENT_RED" \
  --accent-yellow "$ACCENT_YELLOW" \
  --accent-info "$ACCENT_INFO"

if [ -n "$SOURCE" ]; then
  set -- "$@" --source "$SOURCE"
fi

if [ -n "$SURFACE_DEEP" ]; then
  set -- "$@" --surface-deep "$SURFACE_DEEP"
fi

if [ -n "$SURFACE_MID" ]; then
  set -- "$@" --surface-mid "$SURFACE_MID"
fi

if [ -n "$FG_MUTED" ]; then
  set -- "$@" --fg-muted "$FG_MUTED"
fi

if [ -n "$FG_MAIN" ]; then
  set -- "$@" --fg-main "$FG_MAIN"
fi

if [ -n "$FG_BRIGHT" ]; then
  set -- "$@" --fg-bright "$FG_BRIGHT"
fi

if [ -n "$FIND_HIGHLIGHT" ]; then
  set -- "$@" --find-highlight "$FIND_HIGHLIGHT"
fi

if [ -n "$ACCENT_ERROR" ]; then
  set -- "$@" --accent-error "$ACCENT_ERROR"
fi

if [ -n "$ACCENT_WARM" ]; then
  set -- "$@" --accent-warm "$ACCENT_WARM"
fi

if [ -n "$ACCENT_ADDED" ]; then
  set -- "$@" --accent-added "$ACCENT_ADDED"
fi

if [ -n "$SHADOW" ]; then
  set -- "$@" --shadow "$SHADOW"
fi

if [ -n "$ANSI_BRIGHT_BLACK" ]; then
  set -- "$@" --ansi-bright-black "$ANSI_BRIGHT_BLACK"
fi

printf 'Running:\n'
printf ' %s' "$@"
printf '\n'

"$@"
