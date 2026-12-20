$Host.UI.RawUI.WindowTitle = 'GEMINI NEON'
Set-Location 'C:\Users\HP\Desktop\unity\Projects\first_try'
$ad = 'gemini'
$emir = Join-Path $PSScriptRoot "emirler\$ad.txt"
Set-Content -Path (Join-Path $PSScriptRoot "emirler\$ad.pid") -Value $PID

while ($true) {
  Clear-Host
  Write-Host '=== GEMINI NEON ===' -ForegroundColor Cyan
  Write-Host 'Isci: oynanis kodu ve cizim.' -ForegroundColor Cyan
  $p = $null
  if (Test-Path $emir) { $p = Get-Content $emir -Raw -Encoding UTF8; Move-Item $emir ($emir + '.gonderildi') -Force; Write-Host ('EMIR: ' + $p) -ForegroundColor White }
  Write-Host ''
  if ($p) { agy --model gemini-4-neon-medium -i $p } else { agy --model gemini-4-neon-medium }
  Write-Host 'Ajan kapandi. Yeni emir bekleniyor...' -ForegroundColor DarkGray
  while (-not (Test-Path $emir)) { Start-Sleep 1 }
}
