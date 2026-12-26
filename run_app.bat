@echo off
setlocal
title GarudaSearch Semantic - Tugas 3 Temu Kembali Informasi
rem ===========================================================================
rem  Menjalankan prototipe web (app.py) memakai virtual environment .venv
rem  di folder project (cadangan: venv lama C:\Users\...\.venvs\tki-tugas3).
rem  Cukup double-click file ini. Tekan Ctrl+C di jendela ini untuk berhenti.
rem ===========================================================================

rem Pindah ke folder tempat file .bat ini berada (folder project)
cd /d "%~dp0"

set "VENV_PY=%~dp0.venv\Scripts\python.exe"
if not exist "%VENV_PY%" set "VENV_PY=%USERPROFILE%\.venvs\tki-tugas3\Scripts\python.exe"

if not exist "%VENV_PY%" (
    echo [ERROR] Python venv tidak ditemukan.
    echo Buat dulu .venv di folder project, lihat bagian Instalasi di README.md
    pause
    exit /b 1
)

rem Jika model E5 sudah ada di cache, pakai mode offline (tidak perlu internet)
if exist "%USERPROFILE%\.cache\huggingface\hub\models--intfloat--multilingual-e5-small" set "HF_HUB_OFFLINE=1"

rem Buka browser otomatis begitu server siap (menunggu maksimal 2 menit)
start "" /b powershell -NoProfile -Command "$ProgressPreference='SilentlyContinue'; for($i=0;$i -lt 120;$i++){try{Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 'http://127.0.0.1:5000/' | Out-Null; Start-Process 'http://127.0.0.1:5000'; break}catch{Start-Sleep -Seconds 1}}"

echo Menjalankan GarudaSearch Semantic dengan:
echo   %VENV_PY%
echo Browser terbuka otomatis di http://127.0.0.1:5000 setelah model selesai dimuat.
echo.
"%VENV_PY%" app.py

echo.
echo Server berhenti.
pause
endlocal
