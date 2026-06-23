# Cyberstrike Bridge

This folder contains a small local bridge for running commands from WSL on both:

- Linux/WSL commands directly
- Windows commands through `powershell.exe`

It is designed to give the agent broad access while still requiring explicit approval
for sensitive operations.

## Safety model

- Safe commands run without prompting.
- Sensitive commands are marked as `needs_approval`.
- Dangerous commands are blocked by default.
- Windows elevation is only allowed when you explicitly approve it.

## Quick start

1. Open Ubuntu in WSL.
2. Run a natural-language task:

```bash
python3 cyberstrike/agent.py -- "acessa meu computador e mostra os processos"
```

3. Or run an explicit Linux command:

```bash
python3 cyberstrike/bridge.py --os linux -- cmd --help
```

4. Or run an explicit Windows command:

```bash
python3 cyberstrike/bridge.py --os windows -- powershell -NoProfile -Command "Get-Process | Select-Object -First 5"
```

5. If the bridge says `needs_approval`, rerun with `--approve`.

## Windows launcher

If PowerShell blocks `cyberstrike.ps1` because it is not digitally signed, use the
Windows launcher instead:

```bat
cyberstrike.cmd "acessa meu computador e mostra os processos"
```

If you really want to use the `.ps1`, launch it with:

```powershell
powershell -ExecutionPolicy Bypass -File .\cyberstrike.ps1 "acessa meu computador e mostra os processos"
```

## GitHub install

After cloning the repository, the simplest commands are:

Windows:

```powershell
.\cyberstrike.cmd "acessa meu computador e mostra os processos"
```

WSL / Linux:

```bash
python3 cyberstrike.py -- "acessa meu computador e mostra os processos"
```

If you want a tiny wrapper:

```bash
./install.sh "acessa meu computador e mostra os processos"
```

Python package install from a GitHub repo:

```bash
python3 -m pip install "git+https://github.com/SEU_USUARIO/SEU_REPO.git"
cyberstrike "acessa meu computador e mostra os processos"
```

## Examples

List files in the current WSL folder:

```bash
python3 cyberstrike/bridge.py --os linux -- ls -la
```

Read a Windows directory:

```bash
python3 cyberstrike/bridge.py --os windows -- powershell -NoProfile -Command "Get-ChildItem C:\\"
```

Install Chromium in Ubuntu:

```bash
python3 cyberstrike/bridge.py --os linux -- sudo snap install chromium
```

Natural language routing through the wrapper:

```bash
./cyberstrike.sh -- "acessa minha maquina e abre o explorador"
```

## Notes

- This bridge does not grant permanent admin rights.
- PowerShell elevation still goes through Windows/UAC when required.
- Adjust `policy.json` to tune what is allowed without approval.
