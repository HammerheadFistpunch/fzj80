param([string]$Blender = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe")
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
if (-not (Test-Path -LiteralPath $Blender)) { throw "Specify Blender 4.5 executable with -Blender." }
$inputFile = Join-Path $root "checkpoints/J80_Shocks_02.blend"
$script = Join-Path $root "source/final01/final.py"
& $Blender -b $inputFile -t 8 --python-exit-code 1 -P $script
if ($LASTEXITCODE -ne 0) { throw "Blender build failed." }
$built = Join-Path $root "source/final01/output/J80_Chassis_Complete_05.blend"
& $Blender -b $built -t 8 --python-exit-code 1 -P (Join-Path $root "source/final01/audit.py")
if ($LASTEXITCODE -ne 0) { throw "Blender audit failed." }
& python (Join-Path $root "source/kinematics.py")
if ($LASTEXITCODE -ne 0) { throw "Pose solve failed. Install numpy and scipy." }
& $Blender -b $built -t 8 --python-exit-code 1 -P (Join-Path $root "source/screen.py")
if ($LASTEXITCODE -ne 0) { throw "Travel screen failed." }
Write-Warning "The existing tie rod intersects the restored radius arms. See validation/screen.json before steering work."
Write-Host "Rebuilt and checked $built."
