# Start the real program in its portable folder, copy some text, check where the data goes, close it. PowerShell 7.
param([string]$App, [string]$Shot)
$ErrorActionPreference = 'Stop'
$exe = Join-Path $App 'Ditto-Okabe.exe'
$user = Join-Path $env:APPDATA 'Ditto'
# A program under the old name in the same folder must count as the same Ditto (one database, one program).
$name = "Ditto Is Now Running $(Join-Path $App 'Ditto.exe')" -replace '\\', '_'
if (Test-Path $user) { throw "$user exists before the test" }
$p = Start-Process $exe -PassThru
$net = @()
function Watch([int]$seconds) {
  for ($i = 0; $i -lt $seconds; $i += 2) {
    Start-Sleep 2; $p.Refresh()
    if ($p.HasExited) { throw "Ditto ended early, code $($p.ExitCode)" }
    $script:net += @(Get-NetTCPConnection -OwningProcess $p.Id -ErrorAction SilentlyContinue)
    $script:net += @(Get-NetUDPEndpoint -OwningProcess $p.Id -ErrorAction SilentlyContinue)
  }
}
Watch 16
$marker = 'okabe-smoke-' + [guid]::NewGuid().ToString('N')
Set-Clipboard -Value $marker
Watch 10
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$r = [Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp = [Drawing.Bitmap]::new($r.Width, $r.Height)
[Drawing.Graphics]::FromImage($bmp).CopyFromScreen(0, 0, 0, 0, $bmp.Size)
$bmp.Save($Shot)
$p.Refresh()
$m = $null
if (-not [Threading.Mutex]::TryOpenExisting($name, [ref]$m)) { throw 'the single-instance name of the old Ditto.exe is not held' }
$m.Dispose()
'modules loaded from the app folder:'
$mods = @($p.Modules | Where-Object { $_.FileName -like "$App*" } | ForEach-Object ModuleName); $mods
foreach ($m in 'ICU_Loader.dll', 'mfc140u.dll', 'vcruntime140.dll') { if ($m -notin $mods) { throw "$m was not loaded from the app folder" } }
if ($net.Count) { $net | Format-Table | Out-String; throw 'Ditto opened a network port or connection' }
'no TCP or UDP use seen'
Start-Process $exe -ArgumentList '/exit' -Wait
if (-not $p.WaitForExit(30000)) { $p.Kill(); throw 'Ditto did not close with /exit' }
"closed, exit code $($p.ExitCode)"
Get-ChildItem $App -File | Format-Table Name, Length | Out-String
foreach ($f in 'Ditto.Settings', 'Ditto.db') { if (-not (Test-Path (Join-Path $App $f))) { throw "$f is not beside the exe" } }
if (Test-Path $user) { throw "something was written to $user" }
python -I okabe/check_db.py (Join-Path $App 'Ditto.db') $marker
if ($LASTEXITCODE -ne 0) { throw 'the copied text is not in the database' }
