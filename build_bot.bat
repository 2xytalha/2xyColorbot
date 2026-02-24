@echo off
cd /d %~dp0

:: Python komutunu bul
set PYTHON_CMD=

python3 --version >nul 2>&1
if %errorlevel% equ 0 ( set PYTHON_CMD=python3 & goto :found )

python --version >nul 2>&1
if %errorlevel% equ 0 ( set PYTHON_CMD=python & goto :found )

py --version >nul 2>&1
if %errorlevel% equ 0 ( set PYTHON_CMD=py & goto :found )

echo [HATA] Python bulunamadi!
pause
exit /b 1

:found
echo [OK] Python: %PYTHON_CMD%
%PYTHON_CMD% --version

:: Eski build kalıntılarını temizle
echo.
echo Eski build dosyalari temizleniyor...
if exist build rmdir /s /q build
if exist dist  rmdir /s /q dist
if exist Spotify.spec del /f Spotify.spec
if exist 2xyColorBot.spec del /f 2xyColorBot.spec

echo.
echo Gerekli kutuphaneler yukleniyor...
%PYTHON_CMD% -m pip install -r requirements.txt
if %errorlevel% neq 0 ( echo [HATA] Kutuphaneler yuklenemedi. & pause & exit /b 1 )

echo.
echo PyInstaller yukleniyor...
%PYTHON_CMD% -m pip install pyinstaller

echo.
echo Uygulama olusturuluyor...
%PYTHON_CMD% -m PyInstaller ^
    --onefile ^
    --console ^
    --clean ^
    --name "Spotify" ^
    --version-file "version_info.txt" ^
    main.py

if %errorlevel% neq 0 ( echo [HATA] Build basarisiz! & pause & exit /b 1 )

echo.
echo Tamamlandi! dist\Spotify.exe hazir.
pause
