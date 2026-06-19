#!/usr/bin/env bash
# release_macos.sh — Upload the macOS DMG to the current GitHub release.
#
# Usage:
#   bash scripts/release_macos.sh
#   bash scripts/release_macos.sh --arch arm64
#
# Requirements:
#   gh CLI authenticated (gh auth login)
#   DMG already built via: bash scripts/build_macos.sh [--arch <arch>]

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

# ── Parse arguments ────────────────────────────────────────────────────────────
TARGET_ARCH="universal2"
while [[ $# -gt 0 ]]; do
    case "$1" in
        --arch) TARGET_ARCH="$2"; shift 2 ;;
        *) echo "Unknown argument: $1"; exit 1 ;;
    esac
done

case "$TARGET_ARCH" in
    universal2|arm64|x86_64) ;;
    *)
        echo "ERROR: Unknown --arch value: '$TARGET_ARCH'"
        echo "       Valid values: universal2 (default), arm64, x86_64"
        exit 1
        ;;
esac

# ── Read version ───────────────────────────────────────────────────────────────
VERSION=$(python3 -c "
import re, pathlib
m = re.search(r'__version__\s*=\s*[\"\\']([^\"\\']+)[\"\\']',
              pathlib.Path('src/hash_turbo/__init__.py').read_text())
print(m.group(1) if m else '')
")
if [[ -z "$VERSION" ]]; then
    echo "ERROR: Could not read __version__ from src/hash_turbo/__init__.py"
    exit 1
fi

TAG="v${VERSION}"
DMG="dist/hash-turbo-${VERSION}-macos-${TARGET_ARCH}.dmg"

echo "Uploading hash-turbo $VERSION ($TARGET_ARCH) to GitHub release $TAG …"

# ── Validate prerequisites ─────────────────────────────────────────────────────
if ! command -v gh &>/dev/null; then
    echo "ERROR: 'gh' CLI not found."
    echo "       Install from https://cli.github.com and run: gh auth login"
    exit 1
fi

if [[ ! -f "$DMG" ]]; then
    echo "ERROR: DMG not found: $DMG"
    echo "       Run first: bash scripts/build_macos.sh --arch $TARGET_ARCH"
    exit 1
fi

# ── Verify the release exists ──────────────────────────────────────────────────
_gh_err=$(gh release view "$TAG" 2>&1 >/dev/null)
_gh_exit=$?
if [[ $_gh_exit -ne 0 ]]; then
    if echo "$_gh_err" | grep -qi "auth login\|GH_TOKEN\|authentication"; then
        echo "ERROR: 'gh' is not authenticated."
        echo "       Run: gh auth login"
    else
        echo "ERROR: GitHub release '$TAG' does not exist."
        echo "       Create it first (e.g. via the /release prompt), then re-run this script."
        echo "       gh said: $_gh_err"
    fi
    exit 1
fi

# ── Strip macOS extended attributes ───────────────────────────────────────────
# Prevents a content-length mismatch error on GitHub caused by xattr forks.
xattr -c "$DMG"
echo "  Extended attributes cleared."

# ── Upload ─────────────────────────────────────────────────────────────────────
gh release upload "$TAG" "$DMG" --clobber
echo ""
echo "Done! Uploaded to GitHub release $TAG:"
echo "  $DMG"
