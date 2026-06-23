param(
  [Parameter(Mandatory = $true, Position = 0)]
  [string[]]$Command
)

$ErrorActionPreference = "Stop"

if (-not $Command -or $Command.Count -eq 0) {
  throw "No command provided."
}

$joined = $Command -join " "

Write-Host "Executing: $joined"

if ($joined -match '(?i)\b(remove-item|del|erase|format|reg|netsh|sc|set-service|stop-service|new-localuser|add-localgroupmember)\b') {
  throw "Command rejected by Windows executor policy."
}

if ($joined -match '(?i)\b(start-process)\b.*-verb\s+runas') {
  Write-Host "This command requests elevation and will trigger UAC."
}

if ($Command[0] -ieq "powershell" -or $Command[0] -ieq "pwsh") {
  & $Command[0] @($Command[1..($Command.Count - 1)])
  exit $LASTEXITCODE
}

& powershell.exe -NoProfile -Command $joined
exit $LASTEXITCODE
