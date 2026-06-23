#!/usr/bin/env python3
from __future__ import annotations

import argparse
import platform
import re
import shlex
import sys
from dataclasses import dataclass

try:
    from .bridge import main as bridge_main
except ImportError:  # pragma: no cover
    from bridge import main as bridge_main  # type: ignore


@dataclass
class Plan:
    os_name: str
    command: list[str]
    requires_approval: bool = False
    explanation: str = ""


WINDOWS_DEFAULTS = {
    "process": ["powershell.exe", "-NoProfile", "-Command", "Get-Process"],
    "files": ["powershell.exe", "-NoProfile", "-Command", "Get-ChildItem"],
    "date": ["powershell.exe", "-NoProfile", "-Command", "Get-Date"],
    "location": ["powershell.exe", "-NoProfile", "-Command", "Get-Location"],
    "whoami": ["powershell.exe", "-NoProfile", "-Command", "whoami"],
    "services": ["powershell.exe", "-NoProfile", "-Command", "Get-Service"],
    "explorer": ["powershell.exe", "-NoProfile", "-Command", "Start-Process explorer.exe"],
}

LINUX_DEFAULTS = {
    "process": ["ps", "aux"],
    "files": ["ls", "-la"],
    "date": ["date"],
    "location": ["pwd"],
    "whoami": ["whoami"],
    "chromium": ["sudo", "snap", "install", "chromium"],
}


def infer_os(text: str, forced: str | None) -> str:
    if forced:
        return forced

    lowered = text.lower()
    if any(token in lowered for token in ("windows", "powershell", "registro", "explorer", "services")):
        return "windows"
    if any(token in lowered for token in ("ubuntu", "wsl", "linux", "bash", "snap", "terminal")):
        return "linux"

    return "windows" if platform.system().lower().startswith("win") else "linux"


def detect_intent(text: str) -> str:
    lowered = text.lower()
    if re.search(r"\b(process|processos|task list)\b", lowered):
        return "process"
    if re.search(r"\b(files|arquivos|pasta|diretorio|diretorio|listar)\b", lowered):
        return "files"
    if re.search(r"\b(date|hora|time|data)\b", lowered):
        return "date"
    if re.search(r"\b(location|caminho|onde estou|current path)\b", lowered):
        return "location"
    if re.search(r"\b(whoami|usuario|user)\b", lowered):
        return "whoami"
    if re.search(r"\b(service|servico|services)\b", lowered):
        return "services"
    if re.search(r"\b(explorer|explorador|abrir pasta)\b", lowered):
        return "explorer"
    if re.search(r"\b(chromium|chrome)\b", lowered):
        return "chromium"
    return "raw"


def strip_addressing_prefix(text: str) -> str:
    prefixes = [
        "acessa meu computador e ",
        "acessar meu computador e ",
        "acesse meu computador e ",
        "acessa minha maquina e ",
        "acessar minha maquina e ",
        "acesse minha maquina e ",
    ]
    lowered = text.lower()
    for prefix in prefixes:
        if lowered.startswith(prefix):
            return text[len(prefix) :]
    return text


def build_plan(text: str, forced_os: str | None) -> Plan:
    cleaned = strip_addressing_prefix(text.strip())
    os_name = infer_os(cleaned, forced_os)
    intent = detect_intent(cleaned)

    if os_name == "windows" and intent in WINDOWS_DEFAULTS:
        return Plan(os_name, WINDOWS_DEFAULTS[intent], explanation=f"inferred Windows intent: {intent}")

    if os_name == "linux" and intent in LINUX_DEFAULTS:
        return Plan(os_name, LINUX_DEFAULTS[intent], explanation=f"inferred Linux intent: {intent}")

    return Plan(os_name, shlex.split(cleaned), requires_approval=True, explanation="fallback to raw command")


def main() -> int:
    parser = argparse.ArgumentParser(description="Cyberstrike natural-language command router.")
    parser.add_argument("--os", choices=("linux", "windows"), help="Force a target OS.")
    parser.add_argument("--approve", action="store_true", help="Confirm execution of a sensitive command.")
    parser.add_argument("text", nargs=argparse.REMAINDER, help="Instruction or command after --")
    args = parser.parse_args()

    text = " ".join(args.text).strip()
    if text.startswith("--"):
        text = text[2:].strip()

    if not text:
        print("Provide an instruction after --.", file=sys.stderr)
        return 2

    plan = build_plan(text, args.os)

    bridge_args = ["--os", plan.os_name]
    if plan.requires_approval or args.approve:
        bridge_args.append("--approve")
    bridge_args += ["--"]
    bridge_args += plan.command

    print(f"{plan.explanation}: {plan.os_name} -> {' '.join(plan.command)}", file=sys.stderr)

    import sys as _sys
    _sys.argv = ["bridge.py", *bridge_args]
    return bridge_main()


if __name__ == "__main__":
    raise SystemExit(main())
