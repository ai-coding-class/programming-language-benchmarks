#!/bin/sh
# Bootstrap a pinned, project-local environment on Linux x86-64.
set -eu
cd "$(dirname "$0")"
if [ "$(uname -sm)" != "Linux x86_64" ]; then
    echo "This lock targets Linux x86-64. For native macOS use ./verify.sh." >&2
    exit 1
fi
case "${1:-}" in
    verify|benchmark) task="./$1.sh"; shift ;;
    *) echo "Usage: ./run-linux.sh verify | benchmark [pilot options]" >&2; exit 2 ;;
esac

export PIXI_HOME="$PWD/.tools/pixi-home"
export PIXI_CACHE_DIR="$PWD/.tools/cache"
version=0.86.0
archive=pixi-x86_64-unknown-linux-musl.tar.gz
digest=2cc953162d7e5d2023d2063743c7c7a1a1f3230d603e25203943246309803479
mkdir -p .tools
bundle=".tools/pixi-$version.tar.gz"
check_bundle() {
    printf '%s  %s\n' "$digest" "$bundle" | sha256sum --check --status
}
if ! check_bundle 2>/dev/null; then
    curl -fsSL --retry 3 --connect-timeout 15 --max-time 180 \
        "https://github.com/prefix-dev/pixi/releases/download/v$version/$archive" -o "$bundle"
    check_bundle || { echo 'Pixi archive checksum mismatch' >&2; exit 1; }
fi
tar -xzf "$bundle" -C .tools pixi
.tools/pixi install --locked
# Keep the locked tools first and expose basic system utilities to the wrappers.
exec env -i HOME="$HOME" PATH="$PWD/.pixi/envs/default/bin:/usr/bin:/bin" "$task" "$@"
