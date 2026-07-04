@echo off
chcp 65001 >nul
title Invoice Manager

echo.
echo  ================================================
echo    Invoice Manager ^& Aplikasi Invoice
echo  ================================================
echo.

:: Pindah ke folder yang sama dengan file .bat ini
cd /d "%~dp0"

:: Cek apakah Python tersedia
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python tidak ditemukan!
    echo  Silakan install Python dari https://python.org
    echo.
    pause
    exit /b 1
)

:: Cek apakah file .env ada (berisi konfigurasi sensitif)
if not exist ".env" (
    echo  [PERINGATAN] File .env tidak ditemukan!
    echo.
    echo  File .env berisi konfigurasi sensitif yang diperlukan.
    echo  Langkah:
    echo    1. Salin  .env.example  menjadi  .env
    echo       copy .env.example .env
    echo    2. Buka .env dengan teks editor
    echo    3. Isi dengan data asli perusahaan Anda
    echo.
    echo  Lanjutkan dengan konfigurasi default? (Y/N)
    set /p LANJUT="  Pilihan: "
    if /i not "%LANJUT%"=="Y" (
        echo  Dibatalkan. Buat file .env terlebih dahulu.
        pause
        exit /b 1
    )
    echo.
)

:: Cek apakah file Excel data ada
:: Coba baca EXCEL_FILE dari .env, default ke invoice_data.xlsx
set EXCEL_TARGET=invoice_data.xlsx
for /f "tokens=2 delims==" %%a in ('findstr /i "EXCEL_FILE" .env 2^>nul') do set EXCEL_TARGET=%%a

if not exist "%EXCEL_TARGET%" (
    echo  [INFO] File data Excel "%EXCEL_TARGET%" tidak ditemukan.
    echo  Membuat template kosong...
    python create_template.py
    echo.
)

:: Install dependencies jika belum ada
echo  Memeriksa dependencies...
pip install -r requirements.txt -q

echo.
echo  Membuka browser...
timeout /t 2 /nobreak >nul
start "" http://127.0.0.1:5000

echo  Server berjalan di http://127.0.0.1:5000
echo  Tekan Ctrl+C untuk menghentikan server.
echo.
python app.py

pause
