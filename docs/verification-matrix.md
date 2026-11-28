# Elysium OS verification matrix

Elysium is not release-ready until each row has a recorded result. Virtual-machine checks do not replace physical laptop checks.

## Installer controls

| Area | Required check | Current state |
| --- | --- | --- |
| Base and desktop choices | Every option can be selected, changed, and summarized accurately | UI not implemented |
| Network selection | Ethernet and Wi-Fi states are displayed; connecting does not expose passwords to the model | UI and installer integration not implemented |
| Driver and package choices | Every control maps to a signed repository package or a clear unsupported result | UI and package resolution not implemented |
| Disk selection | Correct target is shown; destructive action requires a separate confirmation; cancel leaves disks untouched | Installer integration not implemented |
| Progress narration | Each spoken message maps to a real installer event and does not announce completion early | Narration not implemented |
| Cancel, back, retry | Each control returns to a safe state and preserves accurate progress | UI not implemented |
| Accessibility | Keyboard-only operation, screen reader labels, focus order, and text alternatives for speech | UI not implemented |

## Boot and installation

1. Verify downloaded package signatures and ISO checksum.
2. Boot the image in QEMU in BIOS and UEFI modes, with and without Secure Boot where supported.
3. Exercise the live desktop and installer path. Record logs and screenshots for each run.
4. Install into a disposable virtual disk, reboot, and confirm user creation, network manager, repositories, graphics session, and updates.
5. Repeat on physical Intel x86_64 and AMD Ryzen 3 x86_64 laptops. Check graphics, Wi-Fi, Ethernet, audio, touchpad, suspend/resume, brightness keys, battery reporting, and external display on each family.
6. Repeat after a failed download, disconnected network, canceled install, and rejected permission request.

## Assistant and model

1. Confirm model service listens only on loopback and can be stopped or unloaded.
2. Measure startup time, RAM use, and response time on the slowest supported laptop.
3. Run tool-call cases for each exposed tool, including malformed arguments, unknown tool names, and prompt-injection attempts on both an Intel x86_64 laptop and an AMD Ryzen 3 x86_64 laptop.
4. Confirm all read-only tools return only the fields in their schemas and never expose Wi-Fi secrets or unrelated files.
5. Confirm write requests display the exact operation and package source, require user approval and OS authorization, and stop on rejection.
6. Confirm tool failures are reported as failures and never summarized as successful actions.

## Completed checks

The current Python prototype has nine passing unit tests for tool validation, package allow-list enforcement, read-only tool routing, and shell-tool rejection. Python syntax, JSON files, and the ISO build script syntax also parse successfully.

No ISO, installer screen, QEMU session, local model, or physical laptop test has been completed yet. The current environment has no `sudo`, `live-build`, `xorriso`, or QEMU installed.
