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

$ErrorActionPreference = "Stop"

if (-not (Test-Path (Join-Path $PSScriptRoot ".git"))) {
    throw "No git repository here. Run this script from the game-intel-report folder."
}

Push-Location $PSScriptRoot
try {
    $existing = git remote 2>$null
    if ($existing -contains "origin") {
        git remote set-url origin $RepoUrl
    } else {
        git remote add origin $RepoUrl
    }

    git branch -M $Branch
    Write-Host "Pushing to $RepoUrl ($Branch) ..." -ForegroundColor Cyan
    git push -u origin $Branch

    $web = $RepoUrl -replace '\.git$', ''
    $name = ($web -split '/')[-1]
    $user = ($web -split '/')[-2]
    Write-Host ""
    Write-Host "Pushed." -ForegroundColor Green
    Write-Host "Next: Settings -> Pages -> Deploy from a branch -> $Branch / (root)"
    Write-Host "      Settings -> Actions -> General -> Read and write permissions"
    Write-Host "Site: https://$user.github.io/$name/"
}
finally {
    Pop-Location
}
