@echo off
chcp 65001 >nul
cd /d %~dp0

echo ================================
echo  ساخت نصب‌کننده رسمی ویندوز
echo  (Inno Setup - مثل بقیه برنامه‌ها)
echo ================================

where python >nul 2>nul
if errorlevel 1 (
  echo Python لازم است فقط روی سیستم سازنده.
  pause
  exit /b 1
)

if not exist .venv (
  python -m venv .venv
)
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo [1/2] ساخت Riaziyar.exe ...
pyinstaller --noconfirm build_exe.spec
if errorlevel 1 (
  echo ساخت برنامه ناموفق بود.
  pause
  exit /b 1
)

echo.
echo [2/2] ساخت Setup با Inno Setup ...
set ISCC=
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe
if "%ISCC%"=="" (
  echo Inno Setup پیدا نشد.
  echo از https://jrsoftware.org/isinfo.php نصب کن و دوباره اجرا کن.
  pause
  exit /b 1
)

"%ISCC%" installer\riaziyar.iss
if errorlevel 1 (
  echo ساخت Setup ناموفق بود.
  pause
  exit /b 1
)

echo.
echo آماده برای دانش‌آموز:
echo   dist\Riaziyar-Setup.exe
echo این فایل نصب ویندوزی واقعی است (نه صفحه دست‌ساز).
echo.
pause
