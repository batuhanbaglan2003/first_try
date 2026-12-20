# Studyo: tek pencere, iki sekme.
# Sekme 1 "Ekip" (2x2):  Gemini Neon   | Yonetici
#                        Gemini Carbon | Copilot
# Sekme 2 "Soru":        DeepSeek Free
# Bolmeler tek tek ve aralarda bekleyerek acilir; tek satirda verince Windows Terminal odagi kaciriyor.
# Not: PowerShell degisken adlarinda buyuk/kucuk harf ayirmaz; $D ile $d ayni degiskendir.
param([string]$Pencere = 'studyo', [string]$SolUst = 'gemini', [string]$SagUst = 'yonetici', [string]$SolAlt = 'carbon', [string]$SagAlt = 'copilot', [string]$SoruSekmesi = 'deepseek-free')
$klasor = $PSScriptRoot
$sh = if (Get-Command pwsh -ErrorAction SilentlyContinue) { 'pwsh' } else { 'powershell' }
function Bolme([string]$ajan) { @($sh, '-NoExit', '-ExecutionPolicy', 'Bypass', '-File', "$klasor\$ajan.ps1") }
wt.exe -w $Pencere new-tab --title 'Ekip' @(Bolme $SolUst); Start-Sleep -Milliseconds 2500
wt.exe -w $Pencere split-pane -V --size 0.5 @(Bolme $SagUst); Start-Sleep -Milliseconds 1500
wt.exe -w $Pencere move-focus left; Start-Sleep -Milliseconds 700
wt.exe -w $Pencere split-pane -H --size 0.5 @(Bolme $SolAlt); Start-Sleep -Milliseconds 1500
wt.exe -w $Pencere move-focus right; Start-Sleep -Milliseconds 700
wt.exe -w $Pencere split-pane -H --size 0.5 @(Bolme $SagAlt); Start-Sleep -Milliseconds 1500
wt.exe -w $Pencere new-tab --title 'Soru' @(Bolme $SoruSekmesi); Start-Sleep -Milliseconds 1500
wt.exe -w $Pencere focus-tab -t 0
