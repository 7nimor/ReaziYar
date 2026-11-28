@echo off
chcp 65001 >nul
cd /d %~dp0

echo ================================
echo  ساخت نصب‌کننده ریاضی‌یار ششم
echo  (فقط برای سازنده - یک‌بار روی ویندوز)
echo ================================
echo.
echo دانش‌آموز فقط فایل نهایی Riaziyar-Setup.exe را می‌گیرد.
echo داخل آن همه پیش‌نیازها هست؛ پایتون جدا لازم نیست.
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo روی این سیستم سازنده، Python لازم است تا Setup ساخته شود.
  echo دانش‌آموزان Python لازم ندارند.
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
echo [1/2] ساخت برنامه کامل Riaziyar.exe ...
pyinstaller --noconfirm build_exe.spec
if errorlevel 1 (
  echo ساخت برنامه ناموفق بود.
  pause
  exit /b 1
)

echo.
echo [2/2] ساخت نصب‌کننده Riaziyar-Setup.exe ...
pyinstaller --noconfirm build_setup.spec
if errorlevel 1 (
  echo ساخت نصب‌کننده ناموفق بود.
  pause
  exit /b 1
)

echo.
echo ================================
echo آماده برای دانش‌آموز:
echo   dist\Riaziyar-Setup.exe
echo ================================
echo همین یک فایل را روی فلش بگذار.
echo دانش‌آموز فقط روی آن دابل‌کلیک می‌کند و نصب می‌شود.
echo.
pause
