$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$TempLatex = Join-Path $Root 'temp\latex'
$Data = Join-Path $Root 'data'
New-Item -ItemType Directory -Force -Path $TempLatex | Out-Null
Push-Location $Root
try {
    & python 'data/scripts/build_body.py'
    if ($LASTEXITCODE -ne 0) { throw "Body validation failed with exit code $LASTEXITCODE" }

    $LatexArgs = @(
        '-interaction=nonstopmode',
        '-halt-on-error',
        '-file-line-error',
        '-synctex=1',
        '-output-directory=temp/latex',
        'main_revised.tex'
    )
    $Passes = @(
        @{ Name = 'pass1'; Log = 'xelatex_pass1_console.txt' },
        @{ Name = 'pass2'; Log = 'xelatex_pass2_console.txt' },
        @{ Name = 'pass3'; Log = 'xelatex_pass3_console.txt' }
    )

    & xelatex @LatexArgs *> (Join-Path $TempLatex $Passes[0].Log)
    if ($LASTEXITCODE -ne 0) { throw "XeLaTeX pass 1 failed with exit code $LASTEXITCODE" }

    & bibtex 'temp/latex/main_revised' *> (Join-Path $TempLatex 'bibtex_console.txt')
    if ($LASTEXITCODE -ne 0) { throw "BibTeX failed with exit code $LASTEXITCODE" }
    Copy-Item -LiteralPath (Join-Path $TempLatex 'main_revised.bbl') -Destination (Join-Path $Data 'final_references.bbl') -Force
    Copy-Item -LiteralPath (Join-Path $TempLatex 'main_revised.blg') -Destination (Join-Path $Data 'final_references.blg') -Force

    & python 'data/scripts/generate_final_assets.py'
    if ($LASTEXITCODE -ne 0) { throw "Asset generation failed with exit code $LASTEXITCODE" }

    & xelatex @LatexArgs *> (Join-Path $TempLatex $Passes[1].Log)
    if ($LASTEXITCODE -ne 0) { throw "XeLaTeX pass 2 failed with exit code $LASTEXITCODE" }
    & xelatex @LatexArgs *> (Join-Path $TempLatex $Passes[2].Log)
    if ($LASTEXITCODE -ne 0) { throw "XeLaTeX pass 3 failed with exit code $LASTEXITCODE" }

    Copy-Item -LiteralPath (Join-Path $TempLatex 'main_revised.bbl') -Destination (Join-Path $Data 'final_references.bbl') -Force
    Copy-Item -LiteralPath (Join-Path $TempLatex 'main_revised.blg') -Destination (Join-Path $Data 'final_references.blg') -Force
    Copy-Item -LiteralPath (Join-Path $TempLatex 'main_revised.pdf') -Destination (Join-Path $Root 'main_revised.pdf') -Force

    & python 'data/scripts/generate_citation_map_v2.py'
    if ($LASTEXITCODE -ne 0) { throw "Citation map generation failed with exit code $LASTEXITCODE" }
    & python 'data/scripts/generate_final_assets.py'
    if ($LASTEXITCODE -ne 0) { throw "Final asset generation failed with exit code $LASTEXITCODE" }
    & python 'data/scripts/write_build_report.py'
    if ($LASTEXITCODE -ne 0) { throw "Build report generation failed with exit code $LASTEXITCODE" }
    & python 'data/scripts/generate_final_assets.py'
    if ($LASTEXITCODE -ne 0) { throw "Manifest refresh after build report failed with exit code $LASTEXITCODE" }
    & python 'data/scripts/verify_final_submission.py'
    if ($LASTEXITCODE -ne 0) { throw "Final submission verification failed with exit code $LASTEXITCODE" }

    Write-Output 'BUILD_OK'
} finally {
    Pop-Location
}
