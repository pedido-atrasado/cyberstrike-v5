#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import platform
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parent
POLICY_PATH = ROOT / "policy.json"


@dataclass
class Decision:
    status: str
    reason: str


def load_policy() -> dict:
    with POLICY_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def normalize_command(parts: list[str]) -> str:
    return " ".join(parts).strip()


def extract_command_text(os_name: str, parts: list[str]) -> str:
    if os_name != "windows" or not parts:
        return normalize_command(parts)

    head = parts[0].lower()
    if head not in {"powershell", "pwsh", "powershell.exe", "pwsh.exe"}:
        return normalize_command(parts)

    for marker in ("-Command", "-c"):
        if marker in parts:
            idx = parts.index(marker)
            if idx + 1 < len(parts):
                return normalize_command(parts[idx + 1 :])

    return normalize_command(parts[1:])


def matches_any(patterns: Iterable[str], command: str) -> str | None:
    for pattern in patterns:
        if re.search(pattern, command):
            return pattern
    return None


def policy_decide(os_name: str, command: str) -> Decision:
    policy = load_policy()
    blocked = matches_any(policy.get("blocked_patterns", []), command)
    if blocked:
        return Decision("blocked", f"matched blocked pattern: {blocked}")

    needs_approval = matches_any(policy.get("needs_approval_patterns", []), command)
    if needs_approval:
        return Decision("needs_approval", f"matched approval pattern: {needs_approval}")

    allow_key = "allow_windows" if os_name == "windows" else "allow_linux"
    allowlist = policy.get(allow_key, [])
    if any(command == item or command.startswith(item + " ") for item in allowlist):
        return Decision("allowed", "matched allowlist")

    return Decision("needs_approval", "not in allowlist")


def run_windows_command(command: list[str]) -> int:
    if not command:
        print("No Windows command provided.", file=sys.stderr)
        return 2

    head = command[0].lower()
    ps_exe = None

    if head in {"powershell", "powershell.exe"}:
        ps_exe = "powershell.exe"
    elif head in {"pwsh", "pwsh.exe"}:
        ps_exe = "pwsh.exe"

    if ps_exe:
        if len(command) >= 2:
            return subprocess.run([ps_exe, *command[1:]], shell=False).returncode
        print("warning: 'powershell' without arguments starts an interactive shell. Use --help for available commands.", file=sys.stderr)
        return 0

    return subprocess.run(["powershell.exe", "-NoProfile", "-Command", normalize_command(command)], shell=False).returncode


def detect_wsl_distro() -> str:
    """Detect the default WSL distro name instead of hardcoding Ubuntu."""
    try:
        result = subprocess.run(
            ["wsl.exe", "-l", "--quiet"],
            capture_output=True, text=True, shell=False, timeout=10,
        )
        lines = [ln.strip() for ln in result.stdout.splitlines() if ln.strip()]
        if lines:
            return lines[0]
    except Exception:
        pass
    return "Ubuntu"


_WSL_DISTRO: str | None = None


def get_wsl_distro() -> str:
    global _WSL_DISTRO
    if _WSL_DISTRO is None:
        _WSL_DISTRO = detect_wsl_distro()
    return _WSL_DISTRO


def run_linux_command(command: list[str]) -> int:
    if not command:
        print("No Linux command provided.", file=sys.stderr)
        return 2

    if platform.system().lower().startswith("win"):
        joined = normalize_command(command)
        distro = get_wsl_distro()
        return subprocess.run(
            ["wsl.exe", "-d", distro, "--", "bash", "-lc", joined],
            shell=False,
        ).returncode

    return subprocess.run(command, shell=False).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Cyberstrike local bridge for WSL and Windows commands.")
    parser.add_argument("--os", choices=("linux", "windows"), help="Target operating system.")
    parser.add_argument("--approve", action="store_true", help="Confirm execution of a sensitive command.")
    parser.add_argument("--show-policy", action="store_true", help="Print the current policy and exit.")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="Command to execute after --")
    args = parser.parse_args()

    if args.show_policy:
        print(POLICY_PATH.read_text(encoding="utf-8"))
        return 0

    if not args.os:
        print("--os is required unless --show-policy is used.", file=sys.stderr)
        return 2

    command = list(args.command)
    if command[:1] == ["--"]:
        command = command[1:]

    if not command:
        print("No command provided. Use -- followed by the command to run.", file=sys.stderr)
        return 2

    normalized = extract_command_text(args.os, command)
    decision = policy_decide(args.os, normalized)

    if decision.status == "blocked":
        print(f"blocked: {decision.reason}", file=sys.stderr)
        return 3

    if decision.status == "needs_approval" and not args.approve:
        print(f"needs_approval: {decision.reason}", file=sys.stderr)
        print("Re-run with --approve if you want to execute this command.", file=sys.stderr)
        return 4

    if args.os == "windows":
        return run_windows_command(command)
    return run_linux_command(command)


if __name__ == "__main__":
    raise SystemExit(main())
