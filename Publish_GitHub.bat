@echo off
setlocal
cd /d "%~dp0"
where git >nul 2>nul || goto missing
where gh >nul 2>nul || goto missing
if not exist ".git\HEAD" goto failed
git status --porcelain || goto failed
gh auth status --hostname github.com >nul 2>nul || (gh auth login --hostname github.com --web --git-protocol https || goto failed)
set "BT_ACCOUNT="
for /f "delims=" %%i in ('gh api user --jq .login') do set "BT_ACCOUNT=%%i"
if /I not "%BT_ACCOUNT%"=="hajar-me" goto account
git remote get-url origin >nul 2>nul && goto existing
gh auth setup-git --hostname github.com || goto failed
gh repo create hajar-me/BookTrack-T18 --private --source=. --remote=origin --push || goto failed
gh repo view hajar-me/BookTrack-T18 --json visibility --jq .visibility | findstr /x PRIVATE >nul || goto failed
git push origin refs/tags/v1.0-test || goto failed
git ls-remote --exit-code origin refs/heads/main || goto failed
start "" https://github.com/hajar-me/BookTrack-T18
pause
exit /b 0
:existing
echo Origin already exists. Review git remote -v before pushing. Nothing overwritten.
goto failed
:account
echo Switch to hajar-me using gh auth switch and retry.
goto failed
:missing
echo Install Git for Windows and GitHub CLI from git-scm.com and cli.github.com. Then reopen this folder.
:failed
echo Publication incomplete. Check GitHub before retrying. See CONTRIBUTING.md.
pause
exit /b 1
