# Elysium OS build and VM route

## What the research found

### linuxlive

The open-source `Eric-Ness/linuxlive` project turns a short YAML specification into a branded Ubuntu or Fedora ISO. Its reusable GitHub Actions workflow builds the ISO, boots it in QEMU in five BIOS and UEFI configurations, and checks installation results. The template is a fast way to get a hosted ISO build and repeatable VM checks without installing a Linux build environment locally.

Limits for Elysium: current desktop choices are GNOME, KDE Plasma, and Cinnamon, not XFCE. Its built-in installer currently erases one whole disk and does not support encryption or dual boot. It is therefore a useful reference and build pipeline, but does not yet satisfy Elysium's lightweight desktop and user-controlled installer requirements. The Fedora path also needs a published image and internet access for installation. Custom root scripts are allowed only in a repository build, and must be reviewed carefully.

### v86_64 in the browser

The open-source `portlandhodl/v86_64` project extends v86 to run x86_64 Linux kernels and ISOs in a browser through WebAssembly. Its project site supports importing a machine profile and streaming large ISO files. This offers a browser-based preview without uploading the ISO to a remote VM provider.

Its limits matter: the emulator has one virtual CPU, a maximum of 4 GiB of guest RAM, no UEFI, no AVX, and no 3D graphics acceleration. The project describes graphical Linux support as in progress. Treat it as an early boot and UI preview, not as proof that Elysium works on Intel or AMD laptops.

The older `copy/v86` emulator and services built on it, including TempMV, do not support 64-bit Linux kernels. They cannot boot the planned amd64 Elysium image.

### QEMU and hardware

QEMU is the stronger next test for the actual ISO. A full run can check BIOS and UEFI boot, installer operation, and first login. KVM acceleration needs a Linux host that exposes hardware virtualization. QEMU's TCG mode can emulate without KVM, but it is slower. A VM cannot confirm a laptop's physical Wi-Fi chipset, firmware load, suspend behavior, graphics acceleration, battery use, or vendor-specific firmware quirks. Those require real Intel and AMD laptops.

## Working sequence

1. Build the Debian/XFCE image from this repository on a Debian or Ubuntu Linux host with `live-build`, `debootstrap`, `xorriso`, and `squashfs-tools`.
2. Preview the ISO in an x86_64 browser emulator if the image boots there. Use the preview only to inspect basic boot and installer presentation.
3. Run QEMU with KVM when available, or TCG when it is not, and check BIOS and UEFI install paths.
4. Move repeatable QEMU checks into a public CI workflow after this repository is placed in a source host. Do not publish an image or grant a third-party app access without Joseph's explicit direction.
5. Test networking and hardware support on real laptops before describing the image as compatible.

## Source links

- linuxlive project: https://github.com/Eric-Ness/linuxlive
- linuxlive distro template: https://github.com/Eric-Ness/linuxlive-distro
- linuxlive GitHub Actions workflow documentation: https://docs.linuxlive.com/spec/github-actions/
- linuxlive known limits: https://docs.linuxlive.com/help/known-limits/
- v86_64 project: https://github.com/portlandhodl/v86_64
- TempMV explanation of its v86 and 32-bit limit: https://tempmv.cloud/guides/bios-and-uefi
- QEMU testing documentation: https://www.qemu.org/docs/master/devel/testing/main.html
