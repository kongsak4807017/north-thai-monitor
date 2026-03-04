$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$root = Split-Path -Parent $scriptDir

$dirs = @("docs","scripts","templates","data","output","logs")
foreach ($d in $dirs) {
  $path = Join-Path $root $d
  if (-not (Test-Path $path)) {
    New-Item -ItemType Directory -Path $path | Out-Null
  }
}

$structureDoc = Join-Path $root "docs\PROJECT_STRUCTURE.md"
if (-not (Test-Path $structureDoc)) {
  $structureLines = @(
    "# Project Structure",
    "",
    "This folder contains a lightweight scaffold for scripts, templates, and docs.",
    "Nothing here is required; use what helps.",
    "",
    "Standard folders",
    "- docs/       Project notes, decisions, and references",
    "- scripts/    Helper scripts for setup, automation, and checks",
    "- templates/  File templates for README, changelog, tasks",
    "- data/       Input data (optional)",
    "- output/     Generated outputs (optional)",
    "- logs/       Runtime logs (optional)",
    "",
    "Bootstrap",
    "Run scripts/bootstrap.ps1 (or scripts/bootstrap.bat) to create any missing standard folders."
  )
  $structureLines | Set-Content -Encoding Ascii -Path $structureDoc
}

$templatesDir = Join-Path $root "templates"
$readmeTemplate = Join-Path $templatesDir "README.template.md"
if (-not (Test-Path $readmeTemplate)) {
  $readmeLines = @(
    "# Project Name",
    "",
    "One-line description.",
    "",
    "## Goals",
    "- ...",
    "",
    "## Setup",
    "- Prereqs",
    "- Install steps",
    "",
    "## Run",
    "- Commands",
    "",
    "## Data",
    "- Inputs:",
    "- Outputs:",
    "",
    "## Notes",
    "- ..."
  )
  $readmeLines | Set-Content -Encoding Ascii -Path $readmeTemplate
}

$changelogTemplate = Join-Path $templatesDir "CHANGELOG.template.md"
if (-not (Test-Path $changelogTemplate)) {
  $changelogLines = @(
    "# Changelog",
    "",
    "## Unreleased",
    "- ...",
    "",
    "## YYYY-MM-DD",
    "- ..."
  )
  $changelogLines | Set-Content -Encoding Ascii -Path $changelogTemplate
}

$taskTemplate = Join-Path $templatesDir "TASK.template.md"
if (-not (Test-Path $taskTemplate)) {
  $taskLines = @(
    "# Task Title",
    "",
    "## Context",
    "- ...",
    "",
    "## Plan",
    "- ...",
    "",
    "## Status",
    "- ...",
    "",
    "## Notes",
    "- ..."
  )
  $taskLines | Set-Content -Encoding Ascii -Path $taskTemplate
}

Write-Host "Bootstrap complete at $root"
