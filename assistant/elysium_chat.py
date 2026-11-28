"""Small local llama.cpp chat bridge; privileged actions are never run here."""

from __future__ import annotations

import json
import platform
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

from action_gate import PACKAGE_CATALOG, prepare_tool_request


HERE = Path(__file__).resolve().parent
API_URL = "http://127.0.0.1:8080/v1/chat/completions"
MODEL = "Qwen3-0.6B-Instruct"
TOOLS = json.loads((HERE / "tool-schema.json").read_text(encoding="utf-8"))
SYSTEM_PROMPT = (HERE / "system-prompt.txt").read_text(encoding="utf-8")


def _read_memory_mib() -> int | None:
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                return round(int(line.split()[1]) / 1024)
    except (OSError, ValueError):
        return None
    return None


def _read_batteries() -> list[dict[str, str]]:
    results = []
    for path in Path("/sys/class/power_supply").glob("*/"):
        try:
            kind = (path / "type").read_text().strip()
            if kind != "Battery":
                continue
            state = (path / "status").read_text().strip()
            charge = (path / "capacity").read_text().strip()
            results.append({"state": state, "charge_percent": charge})
        except OSError:
            continue
    return results


def _graphics_devices() -> list[str]:
    try:
        result = subprocess.run(
            ["lspci", "-nn"], capture_output=True, text=True, timeout=2, check=False
        )
    except (OSError, subprocess.TimeoutExpired):
        return []
    return [line.strip() for line in result.stdout.splitlines() if "VGA compatible controller" in line or "3D controller" in line]


def system_summary() -> dict:
    cpu = "unknown"
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.lower().startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    return {
        "architecture": platform.machine(),
        "kernel": platform.release(),
        "cpu": cpu,
        "memory_total_mib": _read_memory_mib(),
        "graphics_devices": _graphics_devices(),
        "batteries": _read_batteries(),
    }


def network_summary() -> dict:
    try:
        result = subprocess.run(
            ["nmcli", "-t", "-f", "TYPE,STATE,DEVICE", "device"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return {"available": False, "reason": "NetworkManager status is unavailable."}
    if result.returncode != 0:
        return {"available": False, "reason": "NetworkManager status is unavailable."}
    devices = []
    for line in result.stdout.splitlines():
        parts = line.split(":", 2)
        if len(parts) == 3:
            devices.append({"type": parts[0], "state": parts[1], "interface": parts[2]})
    return {"available": True, "devices": devices}


def run_read_only_tool(name: str, arguments: dict) -> dict:
    proposal = prepare_tool_request(name, arguments)
    if proposal.access != "read-only":
        raise ValueError("This prototype only executes read-only tools.")
    if name == "system_summary":
        return system_summary()
    if name == "network_summary":
        return network_summary()
    if name == "available_package_choices":
        return {"packages": [{"id": key, "description": value} for key, value in PACKAGE_CATALOG.items()]}
    raise ValueError("Tool is not implemented in this prototype.")


def request_model(messages: list[dict]) -> dict:
    body = json.dumps({
        "model": MODEL,
        "messages": messages,
        "tools": TOOLS,
        "tool_choice": "auto",
        "stream": False,
        "temperature": 0.3,
        "max_tokens": 512,
    }).encode()
    request = urllib.request.Request(
        API_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            return json.loads(response.read())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Local model request failed: {error}") from error


def chat_once(messages: list[dict]) -> tuple[str, list[dict]]:
    response = request_model(messages)
    choice = response["choices"][0]["message"]
    messages.append(choice)
    calls = choice.get("tool_calls") or []
    for call in calls:
        name = call["function"]["name"]
        arguments = json.loads(call["function"].get("arguments") or "{}")
        proposal = prepare_tool_request(name, arguments)
        if proposal.access == "read-only":
            result = run_read_only_tool(name, arguments)
        else:
            result = {
                "status": "approval_required",
                "proposal": proposal.summary,
                "requires_package_preview": proposal.requires_package_preview,
                "execution": "not_available_in_this_prototype",
            }
        messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result)})
    return choice.get("content") or "", messages


def main() -> None:
    print("Elysium local assistant prototype. Read-only hardware and network tools are enabled.")
    print("Package requests only create proposals. No system changes can be made yet.")
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    while True:
        try:
            prompt = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if prompt.lower() in {"quit", "exit"}:
            break
        if not prompt:
            continue
        messages.append({"role": "user", "content": prompt})
        try:
            answer, messages = chat_once(messages)
            while messages[-1].get("role") == "tool":
                answer, messages = chat_once(messages)
            print(f"Elysium: {answer}")
        except (RuntimeError, ValueError, KeyError, json.JSONDecodeError) as error:
            print(f"Elysium: I couldn't complete that request. {error}")


if __name__ == "__main__":
    main()
