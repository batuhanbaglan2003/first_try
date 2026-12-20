# Bir ajana emir gonderir. Ajan studyo penceresinde kendi bolmesinde aciksa emir ORADA acilir
# (bolmedeki eski ajan oturumu kapatilir, yerine emirli yeni oturum gelir). Aciksa degilse yeni sekme acilir.
# DIKKAT: ajan o an bir is yapiyorsa yarida kalir. Sadece isi bitmis ajana gonder.
# Kullanim: powershell -File Tools\ajanlar\gonder.ps1 -Ajan gemini -Emir "..."
# Ajan: gemini | yonetici | carbon | copilot | deepseek-free | opus
param([Parameter(Mandatory)][string]$Ajan, [string]$Emir, [string]$Baslik)
$d = $PSScriptRoot
if (-not (Test-Path "$d\$Ajan.ps1")) { Write-Error "Boyle bir ajan yok: $Ajan"; exit 1 }
if ($Emir) { Set-Content -Path "$d\emirler\$Ajan.txt" -Value $Emir -Encoding UTF8 -NoNewline }
$pidFile = "$d\emirler\$Ajan.pid"
$hostPid = 0
if (Test-Path $pidFile) { $hostPid = [int](Get-Content $pidFile) }
$hostProc = if ($hostPid) { Get-CimInstance Win32_Process -Filter "ProcessId=$hostPid" } else { $null }
if ($hostProc -and $hostProc.CommandLine -match [regex]::Escape("$Ajan.ps1")) {
    Get-CimInstance Win32_Process -Filter "ParentProcessId=$hostPid" | ForEach-Object { taskkill /PID $_.ProcessId /T /F | Out-Null }
    Write-Host "Gonderildi: $Ajan (kendi bolmesinde)"
} else {
    if (-not $Baslik) { $Baslik = $Ajan }
    wt.exe -w studyo new-tab --title $Baslik powershell -NoExit -ExecutionPolicy Bypass -File "$d\$Ajan.ps1"
    Write-Host "Gonderildi: $Ajan (yeni sekme; ajanin bolmesi acik degildi)"
}
