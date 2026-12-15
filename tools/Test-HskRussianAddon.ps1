[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Archive,
    [Parameter(Mandatory)][string]$ExpectedRevision
)
$ErrorActionPreference = 'Stop'
$checksumFile = "$Archive.sha256"
$actualChecksum = (Get-FileHash -LiteralPath $Archive -Algorithm SHA256).Hash.ToLowerInvariant()
$expectedChecksum = (Get-Content -LiteralPath $checksumFile -Raw).Trim()
if ($expectedChecksum -cne "$actualChecksum  $([IO.Path]::GetFileName($Archive))") { throw 'Archive checksum mismatch' }
$zip = [IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $Archive).Path)
try {
    $root = 'Local-HSK-Russian-Supplement/'
    $entries = @{}
    foreach ($entry in $zip.Entries) {
        $name = $entry.FullName.Replace('\','/')
        if (!$name.StartsWith($root, [StringComparison]::Ordinal) -or $name.Contains('../')) { throw "Unexpected archive path: $name" }
        if ($name.EndsWith('/')) { continue }
        $relative = $name.Substring($root.Length)
        if ($entries.ContainsKey($relative)) { throw "Duplicate archive entry: $relative" }
        $entries[$relative] = $entry
    }
    function Read-EntryText($entry) {
        $reader = [IO.StreamReader]::new($entry.Open())
        try { $reader.ReadToEnd() } finally { $reader.Dispose() }
    }
    foreach ($required in 'build-manifest.json','Assemblies/LocalHskRussian.dll','About/About.xml','README.md','CREDITS.md','Compatibility/LocalHskRussian.csproj') {
        if (!$entries.ContainsKey($required)) { throw "Missing package file: $required" }
    }
    $manifest = (Read-EntryText $entries['build-manifest.json']) | ConvertFrom-Json
    if ($manifest.schemaVersion -ne 1 -or $manifest.target -cne 'hsk-russian-addon' -or $manifest.revision -cne $ExpectedRevision -or $manifest.dirty -ne $false) {
        throw 'Package must identify expected clean source revision and addon target'
    }
    $listed = @{}
    foreach ($file in $manifest.files) {
        if ($listed.ContainsKey($file.path) -or !$entries.ContainsKey($file.path)) { throw "Invalid manifest entry: $($file.path)" }
        $listed[$file.path] = $true
        $stream = $entries[$file.path].Open()
        try { $hash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($stream)).ToLowerInvariant() } finally { $stream.Dispose() }
        if ($hash -cne $file.sha256) { throw "File hash mismatch: $($file.path)" }
    }
    if ($entries.Count -ne ($listed.Count + 1)) { throw 'Package contains files absent from manifest' }
    $dlls = @($entries.Keys | Where-Object { $_ -like '*.dll' })
    if ($dlls.Count -ne 1 -or $dlls[0] -cne 'Assemblies/LocalHskRussian.dll') { throw 'Package must contain only addon DLL' }
    $readme = Read-EntryText $entries['README.md']
    if ($readme -match '\]\(docs/localization/1\.7-ru/MAIN-PROFILE-2026-12-13\.md\)') { throw 'Packaged README report links must use repository URLs' }
    $seedPath = 'Languages/Russian/DefInjected/SeedsPlease.SeedDef/LocalFullRussian.xml'
    $racePath = 'Languages/Russian/DefInjected/AlienRace.ThingDef_AlienRace/LocalFullRussian.xml'
    foreach ($path in $seedPath, $racePath) {
        if (!$entries.ContainsKey($path)) { throw "Missing subtype translations: $path" }
    }
    $seeds = [xml](Read-EntryText $entries[$seedPath])
    $seedKeys = @($seeds.DocumentElement.ChildNodes | Where-Object NodeType -eq 'Element' | ForEach-Object Name)
    if ($seedKeys.Count -ne 128 -or @($seedKeys | Select-Object -Unique).Count -ne 128 -or @($seedKeys | Where-Object { $_ -cnotmatch '^Seed[^.]+\.(label|description)$' }).Count -ne 0) {
        throw 'Expected 128 unique seed label/description bindings in SeedsPlease.SeedDef'
    }
    $seedNames = @($seedKeys | ForEach-Object { $_ -creplace '\.(label|description)$', '' } | Select-Object -Unique)
    if ($seedNames.Count -ne 64) { throw 'Expected paired labels and descriptions for 64 seeds' }
    $races = [xml](Read-EntryText $entries[$racePath])
    $raceKeys = @($races.DocumentElement.ChildNodes | Where-Object NodeType -eq 'Element' | ForEach-Object Name)
    $expectedRaceKeys = @('Alien_Asari', 'ChjAndroid', 'ChjBattleDroid', 'ChjDroid') | ForEach-Object { "$_.label"; "$_.description" }
    if ($raceKeys.Count -ne 8 -or @(Compare-Object $expectedRaceKeys $raceKeys -CaseSensitive).Count -ne 0) { throw 'Incorrect alien race subtype bindings' }
    $parent = [xml](Read-EntryText $entries['Languages/Russian/DefInjected/ThingDef/LocalFullRussian.xml'])
    if (@($parent.DocumentElement.ChildNodes | Where-Object { $_.Name -in $seedKeys -or $_.Name -in $raceKeys }).Count -ne 0) {
        throw 'Subtype translations must not also be injected through parent ThingDef'
    }
    $corrections = (Read-EntryText $entries['Compatibility/DefCorrections.json']) | ConvertFrom-Json
    foreach ($trophy in 'ThrumboHorn','AlphaThrumboHorn','ElephantTusk','MastodonTusk') {
        $matchesForTrophy = @($corrections | Where-Object Path -CEQ "$trophy.description")
        if ($matchesForTrophy.Count -ne 1) { throw "Expected one description correction for $trophy" }
        $entry = $matchesForTrophy[0]
        if ($entry.RequiredMod -cne 'ceteam.combatextended' -or $entry.Type -cne 'Verse.ThingDef' -or
            $entry.File -cne 'Items_Exotic.xml' -or $entry.Previous -notmatch 'оружи' -or
            $entry.Russian -notmatch '[а-я]' -or $entry.Russian -match 'оружи|легче|быстрее|удар') {
            throw "Incorrect CE trophy description or guard for $trophy"
        }
    }
    $translations = 0
    foreach ($name in $entries.Keys) {
        if ($name -like '*.xml') {
            $xml = [xml](Read-EntryText $entries[$name])
            if ($name -like 'Languages/*') {
                if ($xml.DocumentElement.Name -cne 'LanguageData') { throw "Invalid translation root: $name" }
                $translations += $xml.DocumentElement.ChildNodes.Where({ $_.NodeType -eq 'Element' }).Count
            }
        } elseif ($name -like '*.json') {
            $null = (Read-EntryText $entries[$name]) | ConvertFrom-Json
        }
    }
    if ($translations -eq 0) { throw 'No translation entries packaged' }
    Write-Output "Verified $($entries.Count) files, $translations translation entries, source $ExpectedRevision"
} finally { $zip.Dispose() }
