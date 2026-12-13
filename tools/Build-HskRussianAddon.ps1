[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$OutputDirectory,
    [string]$RimWorldRoot = 'C:\Program Files (x86)\Steam\steamapps\common\RimWorld',
    [string]$BuildRoot = (Join-Path ([IO.Path]::GetTempPath()) 'hsk-russian-addon'),
    [switch]$UseReferenceAssemblies
)
$ErrorActionPreference = 'Stop'
$repository = Split-Path -Parent $PSScriptRoot
$modSource = $repository
if (!$UseReferenceAssemblies) {
    foreach ($file in 'Assembly-CSharp.dll','UnityStubs.dll','Mods\Harmony\Assemblies\0Harmony.dll') {
        if (!(Test-Path -LiteralPath (Join-Path $RimWorldRoot $file))) { throw "Missing game reference: $file" }
    }
}
$revision = (& git -C $repository rev-parse HEAD).Trim()
if ($LASTEXITCODE) { throw 'Cannot determine source revision' }
$dirty = @(& git -C $repository status --porcelain).Count -gt 0
$buildDirectory = Join-Path $BuildRoot ([guid]::NewGuid().ToString('N'))
$modStage = Join-Path $buildDirectory 'Local-HSK-Russian-Supplement'
New-Item -ItemType Directory -Path $modStage -Force | Out-Null
foreach ($directory in 'About','Languages','Compatibility') {
    Copy-Item -LiteralPath (Join-Path $modSource $directory) -Destination $modStage -Recurse
}
foreach ($file in 'README.md','CREDITS.md') {
    Copy-Item -LiteralPath (Join-Path $modSource $file) -Destination $modStage
}
$assemblyDirectory = Join-Path $modStage 'Assemblies'
$intermediate = (Join-Path $buildDirectory 'obj') + [IO.Path]::DirectorySeparatorChar
& dotnet build (Join-Path $modSource 'Compatibility\LocalHskRussian.csproj') -c Release -o $assemblyDirectory "-p:RimWorldRoot=$RimWorldRoot" "-p:BaseIntermediateOutputPath=$intermediate" "-p:UseReferenceAssemblies=$($UseReferenceAssemblies.IsPresent.ToString().ToLowerInvariant())"
if ($LASTEXITCODE) { throw 'Addon compilation failed' }
# Ship only our assembly. Game and Harmony dependencies are supplied by RimWorld.
Get-ChildItem -LiteralPath $assemblyDirectory -File | Where-Object Name -ne 'LocalHskRussian.dll' | Remove-Item -Force
$files = @(Get-ChildItem -LiteralPath $modStage -Recurse -File | ForEach-Object {
    @{ path = [IO.Path]::GetRelativePath($modStage,$_.FullName).Replace('\','/'); sha256 = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant() }
} | Sort-Object { $_.path })
@{ schemaVersion = 1; revision = $revision; dirty = $dirty; target = 'hsk-russian-addon'; files = $files } | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $modStage 'build-manifest.json') -Encoding utf8
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
$suffix = if ($dirty) { '-working' } else { '' }
$archive = Join-Path $OutputDirectory ("HSK-Russian-Addon-" + $revision.Substring(0,10) + $suffix + '.zip')
if (Test-Path -LiteralPath $archive) { throw "Archive already exists: $archive" }
Compress-Archive -LiteralPath $modStage -DestinationPath $archive -CompressionLevel Optimal
$checksum = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
"$checksum  $([IO.Path]::GetFileName($archive))" | Set-Content -LiteralPath "$archive.sha256" -Encoding ascii
Write-Output $archive
