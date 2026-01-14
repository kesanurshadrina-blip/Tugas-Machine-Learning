@echo off
REM Script untuk memulai Prediksi Churn Server
REM Pastikan Anda berada di direktori yang benar

echo.
echo ========================================
echo  Prediksi Churn Pelanggan - Server
echo ========================================
echo.

REM Cek apakah Python terinstall
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python tidak terinstall atau tidak ada di PATH
    echo Silakan install Python terlebih dahulu dari https://www.python.org/
    pause
    exit /b 1
)

REM Cek apakah file requirements.txt ada
if not exist "requirements.txt" (
    echo [ERROR] File requirements.txt tidak ditemukan
    echo Pastikan Anda menjalankan script ini dari direktori yang benar
    pause
    exit /b 1
)

REM Cek apakah file main.py ada
if not exist "main.py" (
    echo [ERROR] File main.py tidak ditemukan
    echo Pastikan Anda menjalankan script ini dari direktori yang benar
    pause
    exit /b 1
)

REM Cek apakah file customer_churn_prediction_dataset.csv ada
if not exist "customer_churn_prediction_dataset.csv" (
    echo [WARNING] File customer_churn_prediction_dataset.csv tidak ditemukan
    echo Dataset mungkin diperlukan untuk menjalankan aplikasi
    echo.
)

echo [INFO] Mengecek dan menginstall dependencies...
echo.

REM Install dependencies dari requirements.txt
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Gagal menginstall dependencies
    echo Silakan cek file requirements.txt dan koneksi internet Anda
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Semua dependencies terinstall dengan sukses!
echo.
echo ========================================
echo  Memulai Server...
echo ========================================
echo.
echo Server akan berjalan di: http://127.0.0.1:8000
echo Buka browser dan akses URL di atas
echo Tekan Ctrl+C untuk menghentikan server
echo.
echo ========================================
echo.

REM Tunggu 3 detik untuk memastikan server siap, lalu buka browser
start /B timeout /t 3 /nobreak
start http://127.0.0.1:8000

REM Jalankan uvicorn server
uvicorn main:app --host 127.0.0.1 --port 8000 --reload

REM Jika server berhenti
echo.
echo [INFO] Server telah dihentikan
pause
