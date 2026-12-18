#!/bin/sh
# Install only the selected client. Never edit global instructions or settings.
set -eu
case "${1:-}" in
  codex) base=.agents ;;
  claude) base=.claude ;;
  *) echo "Usage: sh install.sh codex|claude [--project]" >&2; exit 2 ;;
esac
if [ "$#" -gt 2 ]; then exit 2; fi
case "${2:-}" in
  "") root=${HOME:?HOME must be set} ;;
  --project) root=$PWD ;;
  *) echo "Expected --project" >&2; exit 2 ;;
esac
src=$(CDPATH='' cd "$(dirname "$0")/ai-sabbath" && pwd -P)
dest="$root/$base/skills/ai-sabbath"
mkdir -p "$root/$base/skills"
mkdir "$dest" || { echo "Cannot create $dest. Existing installs are preserved." >&2; exit 1; }
cp -R "$src/references" "$dest/"
cp -R "$src/scripts" "$src/HANDOFF.md" "$dest/"
if [ "$1" = claude ]; then
  sed '1a\
disable-model-invocation: true
' "$src/SKILL.md" > "$dest/SKILL.md"
else
  cp -R "$src/agents" "$dest/"
  cp "$src/SKILL.md" "$dest/"
fi
printf 'Installed %s\n' "$dest"
