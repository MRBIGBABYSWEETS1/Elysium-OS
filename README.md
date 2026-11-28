# Elysium OS

Elysium OS is a lightweight, Debian-based Linux system with a guided installer. The first prototype targets Intel x86_64 and AMD Ryzen 3 x86_64 laptops and offers an XFCE desktop. Elysium narrates installation progress, while the installer and package manager perform the actual system changes.

## Prototype boundary

This repository starts with a reproducible Debian Live build configuration. It does not yet contain a custom installer UI, a language model, or privileged AI control. The first milestone is a bootable live image with XFCE, networking, common Intel and AMD firmware, and Calamares available for installation. Later milestones add the Elysium setup screens, desktop choices, and a narrowly scoped approval service.

The assistant prototype uses a local llama.cpp service with small Qwen3 model candidates. It proposes typed operations; it never gets a root shell or Wi-Fi credentials. System changes require a visible approval and a narrow privileged helper. See [assistant/README.md](assistant/README.md).

## Build host

Use a Debian 13 (trixie) x86_64 build host with `live-build`, `debootstrap`, `xorriso`, and `squashfs-tools` installed. The build script checks for `lb`; it does not install host packages or modify the host system.

```sh
sudo apt install live-build debootstrap xorriso squashfs-tools
sudo bash ./scripts/build-iso.sh
```

The resulting image is written to `build/elysium-os-amd64.hybrid.iso`.

The GitHub Actions workflow builds the image and checks that the ISO reaches Linux kernel startup under QEMU. It does not yet verify the graphical installer or hardware-specific behavior.

## Current status

The package manifest and build configuration are a starting point and need a successful ISO build plus virtual-machine installation before they should be treated as a release. This workspace is Debian 13, but the required `live-build` and `xorriso` commands are not installed, so an ISO has not been produced. The initial Calamares settings come from Debian and will be rebranded for Elysium in a later milestone.

The local assistant now has a llama.cpp API bridge, a system prompt, typed tool schemas, read-only hardware/network/package-catalog tools, and a gate that rejects unknown tools and package IDs. A write request only becomes an approval proposal; package installation is deliberately not wired up yet. The model itself is not downloaded or running.

Online research found an open-source alternative build pipeline, `linuxlive`, that assembles branded Ubuntu or Fedora images and boot-tests them in QEMU through a reusable GitHub Actions workflow. It currently supports GNOME, KDE, and Cinnamon, but not XFCE, and its installer erases a whole disk. That makes it useful as a reference and quick hosted build path, but not a drop-in replacement for Elysium's lightweight desktop and installer goals. The current Debian/XFCE build stays the working direction while we borrow the stronger ISO and VM test ideas.

For a browser preview, `v86_64` is an open-source WebAssembly PC emulator with experimental x86_64 Linux ISO support. It runs locally in the browser and can import an ISO. It has one emulated CPU, up to 4 GiB guest memory, no UEFI, and no 3D acceleration, so it is suitable for a rough boot and installer preview only. It cannot validate real laptop Wi-Fi, firmware, graphics acceleration, or Secure Boot. See [docs/vm-options.md](docs/vm-options.md).

The release checklist for every installer control, boot path, hardware function, and assistant permission is in [docs/verification-matrix.md](docs/verification-matrix.md).

## Planned milestones

1. Build and boot the Debian Live image.
2. Confirm XFCE, wired networking, Wi-Fi, and graphics on Intel x86_64 and AMD Ryzen 3 x86_64 laptops.
3. Add branded setup screens with progress messages driven by real installer events.
4. Add desktop and software selection, using signed Debian repositories.
5. Add an approval-gated helper with fixed, typed actions and no arbitrary command execution.
6. Keep the post-install assistant unprivileged and optional.
