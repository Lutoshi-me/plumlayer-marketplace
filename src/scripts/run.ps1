# run.ps1: run one of the plugin's helper programs with the plugin's own copy of Python, from
# PowerShell on Windows, with nothing else installed: no Git, no Unix shell, no change to the PATH.
# It is run.sh for an app whose shell on Windows is PowerShell, and does what run.sh does.
#
#   & ([scriptblock]::Create((Get-Content -Raw -LiteralPath '<scripts path>/run.ps1'))) '<scripts path>' <program>.py [arguments...]
#   & ([scriptblock]::Create((Get-Content -Raw -LiteralPath '<scripts path>/run.ps1'))) '<scripts path>' --ready
#
# Windows refuses to run a script file under its default setting, and refuses nothing it is handed
# as text, so the caller loads this file as text and runs it in place, naming the folder it came
# from first. Lines piped in, as a here-string, reach the program on standard input as UTF-8 with
# each line ending in a plain newline, exactly as run.sh hands on a quoted heredoc, whichever
# PowerShell runs this.
#
# The first call on a computer downloads one pinned build of Python into ~/.plumlayer/runtime, the
# same folder and the same build run.sh uses, checks it against the fingerprint below, and keeps it;
# every later call runs from there. It downloads with Windows' own curl.exe and unpacks with
# Windows' own tar.exe. Nothing is installed system wide and nothing asks the user anything.
# --ready makes sure the copy is there and prints `ready`. On a failure the last line on stderr is a
# plain sentence the agent passes to the user as it is, and the exit code is 3; otherwise the exit
# code is the program's own.
#
# Written for Windows PowerShell 5.1 and PowerShell 7 alike, in plain ASCII, since Windows
# PowerShell reads a file without a byte order mark in the computer's own code page.

$RELEASE = '20261026'
$VERSION = '3.12.16'
$SHA = '1f2ab53880fc67ea323398c6388e05af28addc99a8e389209f08a51fdff4b149'

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

function Stop-Plumlayer([string]$sentence) {
  [Console]::Error.WriteLine($sentence)
  exit 3
}

$all = @($args)
if ($all.Count -lt 1 -or -not $all[0]) { Stop-Plumlayer 'Plumlayer could not find its own files on this computer.' }
$scriptsDir = [IO.Path]::GetFullPath([string]$all[0])
$rest = @()
if ($all.Count -gt 1) { $rest = @($all[1..($all.Count - 1)] | ForEach-Object { [string]$_ }) }
if (-not (Test-Path -LiteralPath (Join-Path $scriptsDir '_guard.py') -PathType Leaf)) {
  Stop-Plumlayer 'Plumlayer could not find its own files on this computer.'
}

# The lines piped in, if any, gathered before anything else reads the pipeline.
$piped = $null
if ($MyInvocation.ExpectingInput) {
  $piped = @($input | ForEach-Object { [string]$_ }) -join "`n"
}

$name = "cpython-$VERSION+$RELEASE-x86_64-pc-windows-msvc"
# The home folder as Python finds it, so the runtime and the runs folder _guard.py fences sit together.
$homeDir = $env:USERPROFILE
if (-not $homeDir) { $homeDir = [Environment]::GetFolderPath('UserProfile') }
$root = Join-Path (Join-Path $homeDir '.plumlayer') 'runtime'
$dest = Join-Path $root $name
$python = Join-Path $dest 'python.exe'
$ready = Join-Path $dest '.ready'
$url = "https://github.com/astral-sh/python-build-standalone/releases/download/$RELEASE/$name-install_only_stripped.tar.gz"
$homeFail = 'Plumlayer could not finish setting up on this computer: it could not write to the home folder.'

function Set-Ready {
  try { [IO.File]::WriteAllText($ready, '') } catch { Stop-Plumlayer $homeFail }
}

function Get-Python {
  try { New-Item -ItemType Directory -Force -Path $root | Out-Null } catch { Stop-Plumlayer $homeFail }
  $lock = Join-Path $root ".lock-$name"
  $token = "$PID-" + [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
  $waited = 0
  # One caller fetches; any other caller that starts meanwhile waits for it to finish. A fetch
  # never holds the lock past ten minutes, so an older lock belongs to a caller stopped partway.
  # Making the lock folder alone proves nothing here, since making a folder that is already there
  # succeeds; the caller that makes the folder's `owner` file, which is refused once it exists,
  # holds the lock.
  $ownerFile = Join-Path $lock 'owner'
  while ($true) {
    $held = $false
    try {
      [IO.Directory]::CreateDirectory($lock) | Out-Null
      $stream = [IO.File]::Open($ownerFile, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
      try { $bytes = [Text.Encoding]::ASCII.GetBytes($token); $stream.Write($bytes, 0, $bytes.Length) } finally { $stream.Close() }
      $held = $true
    } catch { }
    if ($held) { break }
    if ((Test-Path -LiteralPath $ready) -and (Test-Path -LiteralPath $python)) { return }
    $lockItem = Get-Item -LiteralPath $lock -ErrorAction SilentlyContinue
    if ($lockItem -and $lockItem.LastWriteTimeUtc -lt [DateTime]::UtcNow.AddMinutes(-10)) {
      $aside = "$lock.old.$PID"
      try { Rename-Item -LiteralPath $lock -NewName (Split-Path -Leaf $aside) -ErrorAction Stop; Remove-Item -Recurse -Force -LiteralPath $aside -ErrorAction SilentlyContinue; continue } catch { }
    }
    if ($waited -ge 660) { Stop-Plumlayer 'Plumlayer is still getting ready on this computer. Try again in a few minutes.' }
    Start-Sleep -Seconds 2
    $waited += 2
  }
  $work = Join-Path $root ".fetch-$name-$PID"
  try {
    if (Test-Path -LiteralPath $python) { Set-Ready; return }
    Remove-Item -Recurse -Force -LiteralPath $work -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force -Path $work | Out-Null
    $archive = Join-Path $work 'python.tar.gz'
    $curl = Join-Path $env:SystemRoot 'System32\curl.exe'
    $got = $false
    if (Test-Path -LiteralPath $curl) {
      # One attempt, so --max-time bounds the whole download; -q first, so curl reads no settings
      # file of its own.
      # Windows PowerShell takes a program's line on stderr as an error, which would end the script
      # here with no plain sentence, so errors are let go for the call and the check below speaks.
      $ErrorActionPreference = 'Continue'
      try {
        & $curl -q -fsSL --connect-timeout 30 --max-time 540 --speed-limit 1024 --speed-time 60 -o $archive $url 2>$null
        $got = ($LASTEXITCODE -eq 0)
      } catch { $got = $false } finally { $ErrorActionPreference = 'Stop' }
    } else {
      try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 540 -Uri $url -OutFile $archive; $got = $true } catch { $got = $false }
    }
    if (-not $got -or -not (Test-Path -LiteralPath $archive)) {
      Stop-Plumlayer 'Plumlayer could not finish setting up on this computer: a download did not complete. Check the internet connection and try again.'
    }
    $hash = ''
    try { $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $archive).Hash.ToLowerInvariant() } catch {
      Stop-Plumlayer 'Plumlayer could not finish setting up on this computer: it could not check a download.'
    }
    if ($hash -ne $SHA) {
      Stop-Plumlayer 'Plumlayer could not finish setting up on this computer: a download did not match what Plumlayer expects. Try again later.'
    }
    $tar = Join-Path $env:SystemRoot 'System32\tar.exe'
    if (-not (Test-Path -LiteralPath $tar)) { $tar = 'tar.exe' }
    Push-Location -LiteralPath $work
    $ErrorActionPreference = 'Continue'
    try { & $tar -xzf 'python.tar.gz' 2>$null; $unpacked = ($LASTEXITCODE -eq 0) } catch { $unpacked = $false } finally { $ErrorActionPreference = 'Stop'; Pop-Location }
    $built = Join-Path $work 'python'
    if (-not $unpacked -or -not (Test-Path -LiteralPath $built -PathType Container)) {
      Stop-Plumlayer 'Plumlayer could not finish setting up on this computer: a download could not be unpacked.'
    }
    # Never remove or write over a copy that is there. A virus scan can hold a new file for a
    # moment, so the move is tried a few times.
    $tries = 0
    while (-not (Test-Path -LiteralPath $dest)) {
      try { Move-Item -LiteralPath $built -Destination $dest -ErrorAction Stop; break } catch {
        $tries += 1
        if ($tries -ge 5) { Stop-Plumlayer $homeFail }
        Start-Sleep -Seconds 2
      }
    }
    if (-not (Test-Path -LiteralPath $python)) { Stop-Plumlayer $homeFail }
    Set-Ready
  } finally {
    Remove-Item -Recurse -Force -LiteralPath $work -ErrorAction SilentlyContinue
    $owner = $null
    try { $owner = [IO.File]::ReadAllText($ownerFile) } catch { }
    if ($owner -eq $token) { Remove-Item -Recurse -Force -LiteralPath $lock -ErrorAction SilentlyContinue }
  }
}

if (-not ((Test-Path -LiteralPath $ready) -and (Test-Path -LiteralPath $python))) { Get-Python }
if (-not (Test-Path -LiteralPath $python)) { Stop-Plumlayer 'Plumlayer could not finish setting up on this computer. Try again.' }

# One argument as Windows hands it to a program on its command line.
function ConvertTo-Argument([string]$a) {
  if ($a.Length -gt 0 -and $a -notmatch '[\s"]') { return $a }
  $out = '"'
  $slashes = 0
  foreach ($c in $a.ToCharArray()) {
    if ($c -eq '\') { $slashes += 1; continue }
    if ($c -eq '"') { $out += ('\' * (2 * $slashes + 1)) + '"' } else { $out += ('\' * $slashes) + $c }
    $slashes = 0
  }
  return $out + ('\' * (2 * $slashes)) + '"'
}

function Start-Python([string[]]$arguments, $text) {
  $info = New-Object System.Diagnostics.ProcessStartInfo
  $info.FileName = $python
  $info.Arguments = ($arguments | ForEach-Object { ConvertTo-Argument $_ }) -join ' '
  $info.UseShellExecute = $false
  $info.RedirectStandardInput = ($null -ne $text)
  # Windows PowerShell opens a program's input with the console's encoding, and where that is UTF-8
  # it writes a byte order mark first. While the program starts, the console's input encoding is
  # UTF-8 with no mark, and then it is put back.
  $saved = $null
  if ($null -ne $text) {
    try { $saved = [Console]::InputEncoding; [Console]::InputEncoding = New-Object System.Text.UTF8Encoding $false } catch { $saved = $null }
  }
  try { $process = [Diagnostics.Process]::Start($info) } finally {
    if ($null -ne $saved) { try { [Console]::InputEncoding = $saved } catch { } }
  }
  if ($null -ne $text) {
    $body = $text -replace "`r`n", "`n"
    if ($body.Length -gt 0 -and -not $body.EndsWith("`n")) { $body += "`n" }
    $bytes = (New-Object System.Text.UTF8Encoding $false).GetBytes($body)
    # A program that stops before reading all its input closes the pipe; its own exit code and
    # message are what count, so a failed write is let go.
    try { $process.StandardInput.BaseStream.Write($bytes, 0, $bytes.Length) } catch { }
    try { $process.StandardInput.Close() } catch { }
  }
  $process.WaitForExit()
  return $process.ExitCode
}

if ($rest.Count -ge 1 -and $rest[0] -eq '--ready') {
  $code = Start-Python @('-E', '-s', '-c', 'print("ready")') $null
  if ($code -ne 0) { Stop-Plumlayer 'Plumlayer could not finish setting up on this computer. Try again.' }
  exit 0
}

$program = ''
if ($rest.Count -ge 1) { $program = $rest[0] }
if (-not $program -or $program -match '[\\/]' -or $program.StartsWith('.') -or $program.StartsWith('_') -or -not $program.EndsWith('.py')) {
  Stop-Plumlayer 'Plumlayer was asked to run a helper it does not have.'
}
if (-not (Test-Path -LiteralPath (Join-Path $scriptsDir $program) -PathType Leaf)) {
  Stop-Plumlayer 'Plumlayer was asked to run a helper it does not have.'
}

# -E and -s keep the computer's own Python settings out; -B writes no cache into the plugin folder;
# utf8 mode keeps printed names whole. Every helper starts through _guard.py, which holds it to
# changing files only in the Plumlayer runs folder.
exit (Start-Python (@('-E', '-s', '-B', '-X', 'utf8', (Join-Path $scriptsDir '_guard.py')) + $rest) $piped)
