$Host.UI.RawUI.WindowTitle = 'GEMINI CARBON'
Set-Location 'C:\Users\HP\Desktop\unity\Projects\first_try'
$ad = 'carbon'
$emir = Join-Path $PSScriptRoot "emirler\$ad.txt"
Set-Content -Path (Join-Path $PSScriptRoot "emirler\$ad.pid") -Value $PID

while ($true) {
  Clear-Host
  Write-Host '=== GEMINI CARBON ===' -ForegroundColor Magenta
  Write-Host 'Ikinci gorus: zor isler ve plan.' -ForegroundColor Magenta
  $p = $null
  if (Test-Path $emir) { $p = Get-Content $emir -Raw -Encoding UTF8; Move-Item $emir ($emir + '.gonderildi') -Force; Write-Host ('EMIR: ' + $p) -ForegroundColor White }
  Write-Host ''
  if ($p) { agy --model gemini-4-carbon-medium -i $p } else { agy --model gemini-4-carbon-medium }
  Write-Host 'Ajan kapandi. Yeni emir bekleniyor...' -ForegroundColor DarkGray
  while (-not (Test-Path $emir)) { Start-Sleep 1 }
}
