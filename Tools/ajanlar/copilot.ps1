$Host.UI.RawUI.WindowTitle = 'COPILOT'
Set-Location 'C:\Users\HP\Desktop\unity\Projects\first_try'
$ad = 'copilot'
$emir = Join-Path $PSScriptRoot "emirler\$ad.txt"
Set-Content -Path (Join-Path $PSScriptRoot "emirler\$ad.pid") -Value $PID

while ($true) {
  Clear-Host
  Write-Host '=== COPILOT ===' -ForegroundColor Blue
  Write-Host 'Ikinci kodcu ve git: kullanici isteyince commit ve push.' -ForegroundColor Blue
  $p = $null
  if (Test-Path $emir) { $p = Get-Content $emir -Raw -Encoding UTF8; Move-Item $emir ($emir + '.gonderildi') -Force; Write-Host ('EMIR: ' + $p) -ForegroundColor White }
  Write-Host ''
  if ($p) { copilot -i $p } else { copilot }
  Write-Host 'Ajan kapandi. Yeni emir bekleniyor...' -ForegroundColor DarkGray
  while (-not (Test-Path $emir)) { Start-Sleep 1 }
}
