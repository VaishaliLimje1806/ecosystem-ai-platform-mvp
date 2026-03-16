@echo off
echo Setting up Git and pushing to GitHub...

REM Check if Git is installed
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Git is not installed. Please install Git from https://git-scm.com/.
    pause
    exit /b 1
)

REM Initialize Git if not already done
if not exist .git (
    git init
    echo Git initialized.
) else (
    echo Git already initialized.
)

REM Create .gitignore if it doesn't exist
if not exist .gitignore (
    echo __pycache__/> .gitignore
    echo *.pyc>> .gitignore
    echo .env>> .gitignore
    echo .venv/>> .gitignore
    echo ecosystem.db>> .gitignore
    echo .gitignore created.
) else (
    echo .gitignore already exists.
)

REM Add all files
git add .
if %errorlevel% neq 0 (
    echo Error adding files.
    pause
    exit /b 1
)

REM Commit (only if there are changes)
git diff --cached --quiet
if %errorlevel% equ 0 (
    echo No changes to commit.
) else (
    git commit -m "Initial commit: Ecosystem Platform MVP with AI features"
    if %errorlevel% neq 0 (
        echo Error committing.
        pause
        exit /b 1
    )
)

REM Set remote for new repo (replace with your repo URL)
set REPO_URL=https://github.com/VaishaliLimje1806/ecosystem-ai-platform-mvp
git remote add origin %REPO_URL% 2>nul
if %errorlevel% neq 0 (
    git remote set-url origin %REPO_URL% 2>nul
)

REM Push to main branch
git push -u origin main
if %errorlevel% neq 0 (
    echo Error pushing. Check your credentials and repo URL.
    pause
    exit /b 1
)

echo Done! Check your GitHub repo at %REPO_URL%.
pause
