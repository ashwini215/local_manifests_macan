#!/usr/bin/env bash
set -euo pipefail

: "${WILD_KERNEL_ROOT:?Set WILD_KERNEL_ROOT to the Android source-tree root.}"
ROOT="$(realpath "$WILD_KERNEL_ROOT")"
GKI="$ROOT/kernel/platform/kernel-6.12"
COMMON="$GKI/common"
SOURCE="$ROOT/sources/baseband-guard"
BBG="$GKI/Baseband-guard"
SECURITY="$COMMON/security"
LINK="$SECURITY/baseband-guard"
EXPECTED_BBG="48d9fdea643bcb41d204541400e9d8656b97a54f"

if [[ ! -d "$SOURCE" || ! -f "$COMMON/security/Kconfig" || ! -f "$SECURITY/Makefile" ]]; then
  echo "Pinned BBG source or common security files are missing; sync the manifest first." >&2
  exit 1
fi
if [[ "$(git -C "$SOURCE" rev-parse HEAD)" != "$EXPECTED_BBG" ]]; then
  echo "BBG source does not match the pinned revision." >&2
  exit 1
fi

if [[ -L "$BBG" ]]; then
  [[ "$(realpath "$BBG")" == "$(realpath "$SOURCE")" ]] || {
    echo "Refusing to replace an unexpected BBG source symlink: $BBG" >&2
    exit 1
  }
elif [[ -e "$BBG" ]]; then
  if [[ ! -d "$BBG" || "$(git -C "$BBG" rev-parse HEAD)" != "$EXPECTED_BBG" ]]; then
    echo "Refusing to use an unexpected BBG source path: $BBG" >&2
    exit 1
  fi
else
  ln -s "$(realpath --relative-to="$GKI" "$SOURCE")" "$BBG"
fi

if [[ -L "$LINK" ]]; then
  [[ "$(realpath "$LINK")" == "$(realpath "$BBG")" ]] || {
    echo "Refusing to replace an unexpected BBG security symlink: $LINK" >&2
    exit 1
  }
elif [[ -e "$LINK" ]]; then
  echo "Refusing to replace an existing BBG security path: $LINK" >&2
  exit 1
else
  ln -s ../../Baseband-guard "$LINK"
fi

KCONFIG="$SECURITY/Kconfig"
if ! grep -Fqx 'source "security/baseband-guard/Kconfig"' "$KCONFIG"; then
  grep -q '^endmenu$' "$KCONFIG" || {
    echo "Could not find endmenu in $KCONFIG." >&2
    exit 1
  }
  sed -i '/^endmenu$/i source "security/baseband-guard/Kconfig"' "$KCONFIG"
fi

MAKEFILE="$SECURITY/Makefile"
grep -Fqx 'obj-$(CONFIG_BBG) += baseband-guard/' "$MAKEFILE" ||
  printf '\nobj-$(CONFIG_BBG) += baseband-guard/\n' >> "$MAKEFILE"
