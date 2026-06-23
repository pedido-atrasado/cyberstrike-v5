$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$bridge = Join-Path $root "cyberstrike\bridge.py"
$agent = Join-Path $root "cyberstrike\agent.py"

$argsList = @($args)
if (-not $argsList -or $argsList.Count -eq 0) {
  throw "Provide a command after --."
}

if ($argsList[0] -eq "--os") {
  if ($argsList.Count -lt 4) {
    throw "Usage: .\cyberstrike.ps1 --os linux|windows [--approve] -- <command>"
  }

  $os = $argsList[1]
  $approve = $false
  $restStart = 2

  if ($argsList.Count -ge 3 -and $argsList[2] -eq "--approve") {
    $approve = $true
    $restStart = 3
  }

  if ($argsList.Count -le $restStart -or $argsList[$restStart] -ne "--") {
    throw "Usage: .\cyberstrike.ps1 --os linux|windows [--approve] -- <command>"
  }

  $command = $argsList[($restStart + 1)..($argsList.Count - 1)]
  $runArgs = @($bridge, "--os", $os)
  if ($approve) {
    $runArgs += "--approve"
  }
  $runArgs += "--"
  $runArgs += $command
  python @runArgs
} else {
  $text = $argsList -join " "
  if ($text.StartsWith("--")) {
    $text = $text.Substring(2).Trim()
  }
  python $agent -- $text
}
