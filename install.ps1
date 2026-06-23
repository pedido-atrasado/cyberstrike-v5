param(
  [Parameter(ValueFromRemainingArguments = $true)]
  [string[]]$Command
)

$ErrorActionPreference = "Stop"
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
  throw "Python nao encontrado no PATH."
}

if (-not $Command -or $Command.Count -eq 0) {
  throw 'Uso: .\install.ps1 "acessa meu computador e mostra os processos"'
}

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
python (Join-Path $root "cyberstrike.py") -- @Command
