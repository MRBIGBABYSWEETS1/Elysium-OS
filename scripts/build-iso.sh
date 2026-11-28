#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="$ROOT/build"

if [[ "$(dpkg --print-architecture 2>/dev/null || true)" != "amd64" ]]; then
  echo "Elysium's first image targets an amd64 build host." >&2
  exit 1
fi

if ! command -v lb >/dev/null 2>&1; then
  echo "live-build is required. On Debian, install: live-build debootstrap xorriso squashfs-tools" >&2
  exit 1
fi

mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

lb config \
  --distribution trixie \
  --architectures amd64 \
  --binary-image iso-hybrid \
  --debian-installer live \
  --archive-areas "main contrib non-free non-free-firmware" \
  --parent-mirror-bootstrap http://deb.debian.org/debian \
  --parent-mirror-chroot http://deb.debian.org/debian \
  --parent-mirror-binary http://deb.debian.org/debian \
  --mirror-bootstrap http://deb.debian.org/debian \
  --mirror-chroot http://deb.debian.org/debian \
  --mirror-binary http://deb.debian.org/debian \
  --mirror-chroot-security http://security.debian.org/debian-security \
  --mirror-binary-security http://security.debian.org/debian-security \
  --apt-recommends false \
  --apt-options "--yes -oAcquire::Retries=3" \
  --linux-flavours amd64 \
  --linux-packages linux-image \
  --bootappend-live "boot=live components username=elysium hostname=elysium locales=en_US.UTF-8 keyboard-layouts=us console=tty0 console=ttyS0,115200n8"

mkdir -p config
cp -a "$ROOT/config/." config/

lb build

IMAGE="$(find . -maxdepth 1 -type f -name '*.iso' ! -name 'elysium-os-amd64.hybrid.iso' -print -quit)"
if [[ -z "$IMAGE" ]]; then
  echo "Build completed without an ISO in $BUILD_DIR" >&2
  exit 1
fi
cp -- "$IMAGE" "$BUILD_DIR/elysium-os-amd64.hybrid.iso"
echo "Created $BUILD_DIR/elysium-os-amd64.hybrid.iso"
