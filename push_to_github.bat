@echo off
title Push to GitHub - Sign Language Recognition
echo Initializing Git repository and pushing to GitHub...
echo Target Repo: https://github.com/mani11422/sign-language-recognition.git
echo.

cd /d "%~dp0"

rem 1. Initialize Git repository if not already initialized
if not exist ".git" (
    echo Initializing local Git repository...
    git init
)

rem 2. Check and set origin remote
git remote remove origin >nul 2>&1
git remote add origin https://github.com/mani11422/sign-language-recognition.git

rem 3. Add files
echo Staging project files...
git add .

rem 4. Commit changes
echo Creating commit...
git commit -m "Initial commit - Real-Time Sign Language Recognition & Sentence Formation System"

rem 5. Rename branch to main and push
echo Renaming branch to main...
git branch -M main

echo Pushing to GitHub repository...
git push -u origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================================
    echo SUCCESS: Project successfully pushed to GitHub!
    echo Repo URL: https://github.com/mani11422/sign-language-recognition
    echo ========================================================
) else (
    echo.
    echo Pushing failed or requires authentication.
    echo If prompted for login, please sign in to GitHub in your terminal.
)

pause
