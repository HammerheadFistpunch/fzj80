param(
    [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe',
    [string]$Game = 'C:\Program Files (x86)\Steam\steamapps\common\BeamNG.drive',
    [string]$LocalWheelSource,
    [switch]$SkipPhysics
)
$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot
Push-Location $repo
try {
    & "$repo\rebuild-final.ps1" -Blender $Blender
    $model = "$repo\source\final01\output\J80_Chassis_Complete_02.blend"
    & $Blender -b $model --python-exit-code 1 -P mule/rails.py
    if ($LASTEXITCODE) {throw "Rail section extraction failed"}
    & python mule/build.py
    if ($LASTEXITCODE) {throw "Physics generation failed"}
    $wheel = @()
    if ($LocalWheelSource) { $wheel = @((Resolve-Path -LiteralPath $LocalWheelSource).Path) }
    & $Blender -b $model --python-exit-code 1 -P mule/visuals.py -- @wheel
    if ($LASTEXITCODE) {throw "Visual export failed"}
    & python mule/build.py
    if ($LASTEXITCODE) {throw "Mesh binding failed"}
    if (!$SkipPhysics) {
        & python mule/test.py $Game
        if ($LASTEXITCODE) {throw "Vehicle test failed"}
    }
    & python mule/package.py
    if ($LASTEXITCODE) {throw "Package check failed"}
} finally {
    Pop-Location
}
