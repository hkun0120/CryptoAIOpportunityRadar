param(
  [Parameter(Mandatory=$true)]
  [string]$Server,
  [string]$RemotePath = "/opt/crypto-ai-opportunity-radar"
)

$ErrorActionPreference = "Stop"

ssh $Server "mkdir -p '$RemotePath'"

$archive = Join-Path $env:TEMP "crypto-ai-opportunity-radar.zip"
if (Test-Path $archive) {
  Remove-Item $archive -Force
}

$items = Get-ChildItem -Force | Where-Object {
  $_.Name -notin @(".git", ".venv", "__pycache__", ".pytest_cache", "reports", "logs", ".env", "config.yaml")
}
Compress-Archive -Path $items.FullName -DestinationPath $archive -Force
scp $archive "${Server}:/tmp/crypto-ai-opportunity-radar.zip"

ssh $Server "cd '$RemotePath' && unzip -o /tmp/crypto-ai-opportunity-radar.zip >/dev/null && rm /tmp/crypto-ai-opportunity-radar.zip && test -f .env || cp .env.example .env && test -f config.yaml || cp config.example.yaml config.yaml && mkdir -p reports logs data && docker compose -f ops/docker-compose.yml build && docker compose -f ops/docker-compose.yml up -d scheduler"

Write-Host "Deployed to ${Server}:$RemotePath"
