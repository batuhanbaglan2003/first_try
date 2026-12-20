$Host.UI.RawUI.WindowTitle = 'CLAUDE OPUS (Antigravity)'
Set-Location 'C:\Users\HP\Desktop\unity\Projects\first_try'
$ad = 'opus'
$emir = Join-Path $PSScriptRoot "emirler\$ad.txt"
Set-Content -Path (Join-Path $PSScriptRoot "emirler\$ad.pid") -Value $PID

while ($true) {
  Clear-Host
  Write-Host '=== CLAUDE OPUS (Antigravity) ===' -ForegroundColor Magenta
  Write-Host 'Sadece cok zor isler (kota kucuk).' -ForegroundColor Magenta
  $p = $null
  if (Test-Path $emir) { $p = Get-Content $emir -Raw -Encoding UTF8; Move-Item $emir ($emir + '.gonderildi') -Force; Write-Host ('EMIR: ' + $p) -ForegroundColor White }
  Write-Host ''
  if ($p) { agy --model claude-opus-5-5-medium -i $p } else { agy --model claude-opus-5-5-medium }
  Write-Host 'Ajan kapandi. Yeni emir bekleniyor...' -ForegroundColor DarkGray
  while (-not (Test-Path $emir)) { Start-Sleep 1 }
}
