$Host.UI.RawUI.WindowTitle = 'YONETICI (DeepSeek Pro)'
Set-Location 'C:\Users\HP\Desktop\unity\Projects\first_try'
$ad = 'yonetici'
$emir = Join-Path $PSScriptRoot "emirler\$ad.txt"
Set-Content -Path (Join-Path $PSScriptRoot "emirler\$ad.pid") -Value $PID
$env:OPENCODE_CONFIG = 'C:\Users\HP\Desktop\unity\Projects\first_try\Tools\ajanlar\opencode-pro.json'
while ($true) {
  Clear-Host
  Write-Host '=== YONETICI (DeepSeek Pro) ===' -ForegroundColor Yellow
  Write-Host 'Emirlerini buraya yaz. Isleri dagitir, kontrol eder, Unity derler.' -ForegroundColor Yellow
  $p = $null
  if (Test-Path $emir) { $p = Get-Content $emir -Raw -Encoding UTF8; Move-Item $emir ($emir + '.gonderildi') -Force; Write-Host ('EMIR: ' + $p) -ForegroundColor White }
  Write-Host ''
  if ($p) { & 'C:\Users\HP\AppData\Local\Programs\@opencodedesktop\resources\opencode-cli.exe' --standalone --prompt $p } else { & 'C:\Users\HP\AppData\Local\Programs\@opencodedesktop\resources\opencode-cli.exe' --standalone }
  Write-Host 'Ajan kapandi. Yeni emir bekleniyor...' -ForegroundColor DarkGray
  while (-not (Test-Path $emir)) { Start-Sleep 1 }
}
