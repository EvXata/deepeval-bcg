#!/usr/bin/env bash
#
# deepeval-bcg — one-command installer
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/EvXata/deepeval-bcg/main/install.sh | bash
#
# Or with options:
#   curl -fsSL https://raw.githubusercontent.com/EvXata/deepeval-bcg/main/install.sh | bash -s -- --project ./my-app
#
# Flags:
#   --project <path>   Install per-project to <path>/.claude/skills/ instead of user-level
#   --version <tag>    Install a specific release tag (default: main)
#   --upgrade          Replace existing installation
#   --no-color         Disable ANSI colors
#
# No API keys required. Skill is Claude-native.

set -euo pipefail

REPO="EvXata/deepeval-bcg"
SKILL_NAME="deepeval"
VERSION="main"
TARGET=""
UPGRADE="0"
COLOR="1"

# ── ANSI helpers ────────────────────────────────────────────────────────────

color() { [[ "$COLOR" == "1" ]] && printf "\033[%sm%s\033[0m" "$1" "$2" || printf "%s" "$2"; }
red()    { color "31" "$1"; }
green()  { color "32" "$1"; }
yellow() { color "33" "$1"; }
blue()   { color "34" "$1"; }
bold()   { color "1"  "$1"; }

# ── Parse flags ─────────────────────────────────────────────────────────────

while [[ $# -gt 0 ]]; do
    case "$1" in
        --project)  TARGET="$2/.claude/skills"; shift 2 ;;
        --version)  VERSION="$2"; shift 2 ;;
        --upgrade)  UPGRADE="1"; shift ;;
        --no-color) COLOR="0"; shift ;;
        --help|-h)
            sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'
            exit 0
            ;;
        *)
            echo "$(red "Unknown flag:") $1" >&2
            echo "Run with --help for usage."
            exit 2
            ;;
    esac
done

# Default: user-level install
if [[ -z "$TARGET" ]]; then
    TARGET="$HOME/.claude/skills"
fi

# ── Pre-flight checks ───────────────────────────────────────────────────────

printf "\n  %s\n\n" "$(bold "deepeval-bcg installer")"

if ! command -v curl >/dev/null && ! command -v wget >/dev/null; then
    echo "  $(red "Need curl or wget. Install one and retry.")" >&2
    exit 1
fi

if ! command -v python3 >/dev/null; then
    echo "  $(yellow "warning: python3 not found. Tier-0 and Tier-1 will not run.")"
    echo "  $(yellow "The skill will still install. Install python3 later to enable T0/T1.")"
fi

if ! command -v git >/dev/null && ! command -v tar >/dev/null; then
    echo "  $(red "Need git or tar to extract the release.")" >&2
    exit 1
fi

# ── Locate or create target dir ─────────────────────────────────────────────

mkdir -p "$TARGET"
SKILL_DIR="$TARGET/$SKILL_NAME"

if [[ -d "$SKILL_DIR" ]]; then
    if [[ "$UPGRADE" == "1" ]]; then
        echo "  $(yellow "Existing install found at $SKILL_DIR — replacing")"
        rm -rf "$SKILL_DIR"
    else
        echo "  $(yellow "Existing install detected at:") $SKILL_DIR"
        echo "  Re-run with $(bold "--upgrade") to replace, or remove manually first."
        exit 0
    fi
fi

# ── Download & install ──────────────────────────────────────────────────────

TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

echo "  $(blue "→") Downloading deepeval-bcg@$VERSION..."

if command -v git >/dev/null; then
    git clone --quiet --depth 1 --branch "$VERSION" "https://github.com/$REPO.git" "$TMP_DIR/repo" 2>&1 | grep -v "^$" || true
elif command -v curl >/dev/null; then
    ARCHIVE="$TMP_DIR/repo.tar.gz"
    curl -fsSL "https://github.com/$REPO/archive/refs/heads/$VERSION.tar.gz" -o "$ARCHIVE"
    mkdir -p "$TMP_DIR/repo"
    tar -xzf "$ARCHIVE" -C "$TMP_DIR/repo" --strip-components=1
fi

if [[ ! -d "$TMP_DIR/repo/.claude/skills/$SKILL_NAME" ]]; then
    echo "  $(red "ERROR:") downloaded archive missing .claude/skills/$SKILL_NAME"
    exit 1
fi

cp -r "$TMP_DIR/repo/.claude/skills/$SKILL_NAME" "$SKILL_DIR"

echo "  $(green "✓") Installed to: $SKILL_DIR"

# ── Optional: install Python deps ───────────────────────────────────────────

if command -v python3 >/dev/null && command -v pip3 >/dev/null; then
    REQ="$SKILL_DIR/scripts/requirements.txt"
    if [[ -f "$REQ" ]]; then
        echo "  $(blue "→") Installing base Python deps from $(basename "$REQ")..."
        # quiet, non-failing — we want the install to succeed even if deps fail
        pip3 install -q -r "$REQ" --user 2>&1 | tail -5 || \
            echo "  $(yellow "warning: pip install failed. Tier-0 still works (stdlib only).")"
        echo "  $(green "✓") Base Python deps attempted"
        echo "  $(blue "ℹ") Optional embedding deps (sentence-transformers, spacy) skipped."
        echo "     They build native wheels and can take minutes. To enable real"
        echo "     semantic faithfulness in Tier-1, run later:"
        echo "       $(blue "  pip3 install -r $SKILL_DIR/scripts/requirements-embeddings.txt --user")"
    fi
fi

# ── Next steps ──────────────────────────────────────────────────────────────

printf "\n  %s\n\n" "$(bold "✓ Install complete.")"

cat <<EOF
  $(bold "Next steps:")

  1. Open Claude Code in any project:
     $(blue "  claude")

  2. The skill is now available. Try:
     $(blue "  /deepeval-amazon          # demo eval on bundled Amazon engagement")
     $(blue "  /deepeval-run <path>      # eval your own artifact")

  3. Share your eval results — every run produces a pre-filled feedback URL.

  $(bold "Documentation:")
     README: https://github.com/$REPO
     Issues: https://github.com/$REPO/issues

  $(bold "No API keys required.") Claude in your session is the judge.

EOF
