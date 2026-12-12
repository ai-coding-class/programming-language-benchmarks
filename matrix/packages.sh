#!/bin/bash
# For a fresh, disposable Kaggle CPU image only. Never install packages on the host.
set -euo pipefail
[[ $(uname -sm) == 'Linux x86_64' && -d /kaggle/working && $EUID == 0 ]] || exit 2
test -d "${OUT:?provide an existing output directory}"
export DEBIAN_FRONTEND=noninteractive
(
timeout 180 apt-get -o Acquire::Retries=1 -qq update
mapfile -t packages < <(cut -f1 matrix/ubuntu.tsv)
mapfile -t pins < <(tr '\t' '=' < matrix/ubuntu.tsv)
timeout 1500 apt-get -o Acquire::Retries=1 install --no-install-recommends -y "${pins[@]}"
dpkg-query -W "${packages[@]}" > "$OUT/packages.tsv"
) &
apt_pid=$!
mkdir -p .tools
cd .tools
fetch() {
  local name=$1 url=$2
  echo "Fetching $name"
  curl -fsSL --retry 1 --connect-timeout 15 --max-time 360 "$url" -o "$name"
  sha256sum "$name" >> "$OUT/downloads.sha256"
  grep -F "  $name" ../matrix/downloads.sha256 | sha256sum -c -
}
(
fetch zig.tar.xz https://ziglang.org/download/0.13.0/zig-linux-x86_64-0.13.0.tar.xz
tar -xf zig.tar.xz
) &
zig_pid=$!
fetch kotlin.zip https://github.com/JetBrains/kotlin/releases/download/v2.1.21/kotlin-compiler-2.1.21.zip
unzip -qo kotlin.zip
(
fetch dart.zip https://storage.googleapis.com/dart-archive/channels/stable/release/3.9.4/sdk/dartsdk-linux-x64-release.zip
unzip -qo dart.zip
) &
dart_pid=$!
(
fetch swift.tgz https://download.swift.org/swift-6.2-release/ubuntu2404/swift-6.2-RELEASE/swift-6.2-RELEASE-ubuntu24.04.tar.gz
tar -xzf swift.tgz
) &
swift_pid=$!
fetch v.zip https://github.com/vlang/v/releases/download/0.4.12/v_linux.zip
unzip -qo v.zip
fetch nelua.tgz https://github.com/edubart/nelua-lang/archive/a58450563e2d2ec49bff499865c8b5cfdf6ff81a.tar.gz
tar -xzf nelua.tgz
fetch fbc.tar.xz https://github.com/freebasic/fbc/releases/download/1.10.1/FreeBASIC-1.10.1-source-bootstrap.tar.xz
tar -xf fbc.tar.xz
cp ../matrix/package*.json .
npm ci --ignore-scripts --no-audit --no-fund --prefix "$PWD"
cp package-lock.json "$OUT/npm-lock.json"
ln -s nelua-lang-a58450563e2d2ec49bff499865c8b5cfdf6ff81a nelua
ln -s FreeBASIC-1.10.1-source-bootstrap freebasic
fetch luau.zip https://github.com/luau-lang/luau/releases/download/0.750/luau-ubuntu.zip
unzip -qo luau.zip -d luau
echo 0.750 > luau/version
fetch cython.whl https://files.pythonhosted.org/packages/34/f8/0b98537f0b4e8c01f76d2a6cf75389987538e4d4ac9faf25836fd18c9689/cython-3.1.4-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
unzip -qo cython.whl -d cython
fetch odin.tgz https://github.com/odin-lang/Odin/releases/download/dev-2026-12/odin-linux-amd64-dev-2026-12.tar.gz
mkdir odin
tar -xzf odin.tgz --strip-components=1 -C odin
fetch lua.tgz https://www.lua.org/ftp/lua-5.5.1.tar.gz
tar -xzf lua.tgz
wait "$apt_pid"
wait "$zig_pid"
wait "$dart_pid"
wait "$swift_pid"
