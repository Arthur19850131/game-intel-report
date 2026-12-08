# Push this report repo to GitHub.
#
#   .\push.ps1 -RepoUrl https://github.com/<you>/game-intel-report.git
#
# Create the empty repository on GitHub first (public, no README/gitignore),
# then run this once. After that the daily workflow keeps it updated.

param(
    [Parameter(Mandatory = $true)]
    [string]$RepoUrl,

    [string]$Branch = "main"
)

# Native commands (git) write progress to stderr; "Stop" would turn that into a
# fatal error on Windows PowerShell 5.1. Check $LASTEXITCODE explicitly instead.
$ErrorActionPreference = "Continue"

if (-not (Test-Path (Join-Path $PSScriptRoot ".git"))) {
    Write-Host "No git repository here. Run this script from the game-intel-report folder." -ForegroundColor Red
    exit 1
}

Push-Location $PSScriptRoot
try {
    $remotes = git remote 2>$null
    if ($remotes -contains "origin") {
        git remote set-url origin $RepoUrl
    } else {
        git remote add origin $RepoUrl
    }
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Could not configure the 'origin' remote." -ForegroundColor Red
        exit 1
    }

    git branch -M $Branch
    Write-Host "Pushing to $RepoUrl ($Branch) ..." -ForegroundColor Cyan
    git push -u origin $Branch

    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "Push failed (git exit $LASTEXITCODE)." -ForegroundColor Red
        Write-Host "Common causes: wrong repo URL, repo not created yet, or no credentials."
        Write-Host "If it asks for a password, use a Personal Access Token (Settings -> Developer settings -> Tokens)."
        exit 1
    }

    $web  = $RepoUrl -replace '\.git$', ''
    $name = ($web -split '/')[-1]
    $user = ($web -split '/')[-2]

    Write-Host ""
    Write-Host "Pushed." -ForegroundColor Green
    Write-Host "  1) Settings -> Pages -> Deploy from a branch -> $Branch / (root) -> Save"
    Write-Host "  2) Settings -> Actions -> General -> Workflow permissions -> Read and write -> Save"
    Write-Host "  3) Actions -> daily-report -> Run workflow (verifies the pipeline)"
    Write-Host "  Site: https://$user.github.io/$name/"
}
finally {
    Pop-Location
}
