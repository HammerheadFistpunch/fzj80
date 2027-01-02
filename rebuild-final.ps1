param([string]$Blender = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe")
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
if (-not (Test-Path -LiteralPath $Blender)) { throw "Specify Blender 4.5 executable with -Blender." }
$inputFile = Join-Path $root "checkpoints/J80_Shocks_02.blend"
$script = Join-Path $root "source/final01/final.py"
& python (Join-Path $root "source/kinematics.py")
if ($LASTEXITCODE -ne 0) { throw "Pose solve failed. Install numpy and scipy." }
& $Blender -b $inputFile -t 8 --python-exit-code 1 -P $script
if ($LASTEXITCODE -ne 0) { throw "Blender build failed." }
$built = Join-Path $root "source/final01/output/J80_Chassis_Complete_16.blend"
& $Blender -b $built -t 8 --python-exit-code 1 -P (Join-Path $root "source/final01/audit.py")
if ($LASTEXITCODE -ne 0) { throw "Blender audit failed." }
& $Blender -b $built -t 8 --python-exit-code 1 -P (Join-Path $root "source/screen.py")
if ($LASTEXITCODE -ne 0) { throw "Travel screen failed." }
Write-Warning "Third member dimensions are provisional. See validation/screen.json."


& $Blender -b $built -t 8 --python-exit-code 1 -P (Join-Path $root "source/check_gearbox.py")
if ($LASTEXITCODE -ne 0) { throw "Input path check failed." }

& $Blender -b $built -t 8 --python-exit-code 1 -P (Join-Path $root "source/check_driveline.py")
if ($LASTEXITCODE -ne 0) { throw "Driveline checks failed." }



& $Blender -b $built -t 8 --python-exit-code 1 -P (Join-Path $root "source/check_case.py")
if ($LASTEXITCODE -ne 0) { throw "Transfer case checks failed." }




& $Blender -b $built -t 8 --python-exit-code 1 -P (Join-Path $root "source/check_crossmember.py")
if ($LASTEXITCODE -ne 0) { throw "Crossmember checks failed." }
& $Blender -b $built -t 8 --python-exit-code 1 -P (Join-Path $root "source/check_radius.py")
if ($LASTEXITCODE -ne 0) { throw "Radius support checks failed." }
Write-Host "Rebuilt and checked $built."
