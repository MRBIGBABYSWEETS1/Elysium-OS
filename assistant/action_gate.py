"""Validate model tool requests and create reviewable action proposals.

This module intentionally does not execute commands or grant privileges.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


PACKAGE_CATALOG = {
    "firefox-esr": "Web browser",
    "vlc": "Media player",
    "libreoffice-writer": "Word processor",
    "gimp": "Image editor",
    "htop": "System monitor",
}


class InvalidToolRequest(ValueError):
    pass


@dataclass(frozen=True)
class ActionProposal:
    tool: str
    arguments: dict[str, Any]
    summary: str
    access: str
    requires_user_approval: bool
    requires_os_authorization: bool
    requires_package_preview: bool = False


def prepare_tool_request(name: str, arguments: dict[str, Any]) -> ActionProposal:
    """Validate one model request. Never executes it."""
    if not isinstance(arguments, dict):
        raise InvalidToolRequest("Tool arguments must be an object.")

    if name == "system_summary":
        _require_exact_keys(arguments, set())
        return ActionProposal(
            tool=name,
            arguments={},
            summary="Read a limited summary of this computer's hardware and battery.",
            access="read-only",
            requires_user_approval=False,
            requires_os_authorization=False,
        )

    if name == "network_summary":
        _require_exact_keys(arguments, set())
        return ActionProposal(
            tool=name,
            arguments={},
            summary="Read connection type and status without exposing saved credentials.",
            access="read-only",
            requires_user_approval=False,
            requires_os_authorization=False,
        )

    if name == "available_package_choices":
        _require_exact_keys(arguments, set())
        return ActionProposal(
            tool=name,
            arguments={},
            summary="List the software choices reviewed for Elysium OS.",
            access="read-only",
            requires_user_approval=False,
            requires_os_authorization=False,
        )

    if name == "install_package_choice":
        _require_exact_keys(arguments, {"package_id"})
        package_id = arguments["package_id"]
        if not isinstance(package_id, str) or package_id not in PACKAGE_CATALOG:
            raise InvalidToolRequest("That package is not in Elysium's reviewed catalog.")
        label = PACKAGE_CATALOG[package_id]
        return ActionProposal(
            tool=name,
            arguments={"package_id": package_id},
            summary=f"Install {label} ({package_id}) from the configured signed repositories.",
            access="system-write",
            requires_user_approval=True,
            requires_os_authorization=True,
            requires_package_preview=True,
        )

    raise InvalidToolRequest("That tool is not available to Elysium.")


def _require_exact_keys(arguments: dict[str, Any], expected: set[str]) -> None:
    actual = set(arguments)
    if actual != expected:
        raise InvalidToolRequest("Tool arguments do not match the approved schema.")
