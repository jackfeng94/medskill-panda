# Medskill Panda Studio: install or update with one command on Windows, then start it.
#
#   powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.ps1 | iex"
#
# Downloads the latest version into %USERPROFILE%\medskill-panda (replacing an older copy there; your
# projects live in "%USERPROFILE%\Medskill Panda Projects" and are not touched), adds "Medskill Panda
# Studio" to the Start menu and the desktop, and starts it. Files fetched by PowerShell carry no
# "downloaded from the internet" mark, so SmartScreen does not ask about the launcher. The launcher
# itself finds Python and offers to install Python and Git for Windows with winget when missing.
# Run the same command again to update.
#
# Options (environment variables): MEDSKILL_PANDA_DIR, MEDSKILL_PANDA_REF (default main),
# MEDSKILL_PANDA_NO_START=1 (install only),
# MEDSKILL_PANDA_NO_PDF=1 (skip PyMuPDF), MEDSKILL_PANDA_NO_CLAUDE=1 (do not install Claude Code),
# MEDSKILL_PANDA_ZIP_URL (another archive).
# Written for Windows PowerShell 5.1 as well as PowerShell 7. Runs inside a function so that an error
# never closes the window it was pasted into.

# Kept apart so that System.Drawing is only touched on Windows (PowerShell resolves type names when
# it compiles a function, and System.Drawing does not load elsewhere).
function New-PandaIcon($png, $icon) {
    # A 256 px PNG stored inside an .ico: the format Windows uses for large icons.
    Add-Type -AssemblyName System.Drawing
    $src = [Drawing.Image]::FromFile($png)
    $bmp = New-Object Drawing.Bitmap 256, 256
    $g = [Drawing.Graphics]::FromImage($bmp)
    $g.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.DrawImage($src, 0, 0, 256, 256)
    $g.Dispose(); $src.Dispose()
    $ms = New-Object IO.MemoryStream
    $bmp.Save($ms, [Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
    $data = $ms.ToArray()
    $fs = [IO.File]::Create($icon)
    $w = New-Object IO.BinaryWriter $fs
    $w.Write([UInt16]0); $w.Write([UInt16]1); $w.Write([UInt16]1)
    $w.Write([Byte]0); $w.Write([Byte]0); $w.Write([Byte]0); $w.Write([Byte]0)
    $w.Write([UInt16]1); $w.Write([UInt16]32); $w.Write([UInt32]$data.Length); $w.Write([UInt32]22)
    $w.Write($data); $w.Close()
}

# The same search as "Start Medskill Panda.bat": the py launcher, python on PATH, then the usual
# install folders. Each candidate must really run Python 3.9+ (the Microsoft Store stub does not).
function Find-PandaPython {
    $tries = @(@('py', '-3'), @('python'), @('python3'))
    $base = if ($env:LOCALAPPDATA) { Join-Path (Join-Path $env:LOCALAPPDATA 'Programs') 'Python' } else { $null }
    foreach ($root in @($base, $env:ProgramFiles)) {
        if (-not $root -or -not (Test-Path -LiteralPath $root)) { continue }
        Get-ChildItem -LiteralPath $root -Directory -Filter 'Python3*' -ErrorAction SilentlyContinue | ForEach-Object {
            $tries += ,@((Join-Path $_.FullName 'python.exe'))
        }
    }
    foreach ($t in $tries) {
        try {
            $rest = @($t | Select-Object -Skip 1)
            & $t[0] @rest -c 'import sys; sys.exit(sys.version_info < (3, 9))' *> $null
            if ($LASTEXITCODE -eq 0) { return ,$t }
        } catch { }
    }
    return $null
}

function Install-MedskillPanda {
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue'   # the progress bar makes Invoke-WebRequest very slow on 5.1
    try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch { }

    $repo = 'jackfeng94/medskill-panda'
    $ref = if ($env:MEDSKILL_PANDA_REF) { $env:MEDSKILL_PANDA_REF } else { 'main' }
    $userHome = if ($env:USERPROFILE) { $env:USERPROFILE } else { $HOME }
    $dest = if ($env:MEDSKILL_PANDA_DIR) { $env:MEDSKILL_PANDA_DIR } else { Join-Path $userHome 'medskill-panda' }
    $url = if ($env:MEDSKILL_PANDA_ZIP_URL) { $env:MEDSKILL_PANDA_ZIP_URL } else { "https://codeload.github.com/$repo/zip/refs/heads/$ref" }
    $appName = 'Medskill Panda Studio'
    $onWindows = [Environment]::OSVersion.Platform -eq [PlatformID]::Win32NT

    if ((Test-Path -LiteralPath $dest) -and -not (Test-Path -LiteralPath (Join-Path (Join-Path $dest '.claude-plugin') 'plugin.json'))) {
        throw "$dest exists and is not a Medskill Panda folder. Move it, or set MEDSKILL_PANDA_DIR to another folder."
    }

    $tmp = Join-Path ([IO.Path]::GetTempPath()) ('medskill-panda-' + [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $tmp | Out-Null
    try {
        Write-Host "Downloading Medskill Panda ($ref)..."
        $zip = Join-Path $tmp 'panda.zip'
        if ($url -like 'file:*') { Copy-Item -LiteralPath ([Uri]$url).LocalPath -Destination $zip }
        else { Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing }

        $x = Join-Path $tmp 'x'
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $root = [IO.Path]::GetFullPath($x).TrimEnd('\', '/') + [IO.Path]::DirectorySeparatorChar
        $archive = [IO.Compression.ZipFile]::OpenRead($zip)
        try {
            foreach ($entry in $archive.Entries) {
                $target = [IO.Path]::GetFullPath((Join-Path $x $entry.FullName))
                if (-not $target.StartsWith($root, [StringComparison]::OrdinalIgnoreCase)) {
                    throw "unsafe path in archive: $($entry.FullName)"
                }
            }
        } finally { $archive.Dispose() }
        [IO.Compression.ZipFile]::ExtractToDirectory($zip, $x)
        $new = Get-ChildItem -LiteralPath $x -Directory | Select-Object -First 1
        if (-not $new -or -not (Test-Path -LiteralPath (Join-Path (Join-Path $new.FullName 'studio') 'server.py'))) {
            throw 'the download does not contain Medskill Panda Studio'
        }

        if (Test-Path -LiteralPath $dest) {
            $old = "$dest.previous"
            if (Test-Path -LiteralPath $old) { Remove-Item -LiteralPath $old -Recurse -Force }
            Move-Item -LiteralPath $dest -Destination $old
        }
        $parent = Split-Path -Parent $dest
        if ($parent -and -not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
        Move-Item -LiteralPath $new.FullName -Destination $dest
        if (Test-Path -LiteralPath "$dest.previous") { Remove-Item -LiteralPath "$dest.previous" -Recurse -Force }
        # Nothing here came through a browser, but clear any mark anyway (Windows only).
        if ($onWindows) {
            Get-ChildItem -LiteralPath $dest -Recurse -File | Unblock-File -ErrorAction SilentlyContinue
        }
    } finally {
        Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
    }

    $version = ''
    try { $version = (Get-Content -LiteralPath (Join-Path (Join-Path $dest '.claude-plugin') 'plugin.json') -Raw -Encoding UTF8 | ConvertFrom-Json).version } catch { }
    Write-Host "Installed Medskill Panda $version in $dest"

    # PyMuPDF lets the agent crop figures and tables out of source PDFs. Installed for the Python that
    # Studio uses, in the user's own site-packages. Not fatal: Studio's Setup page can install it later.
    $py = Find-PandaPython
    if ($py) {
        $saved = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        try {
            $rest = @($py | Select-Object -Skip 1)
            & $py[0] @rest -B (Join-Path (Join-Path $dest 'studio') 'install_pdf.py')
            # Claude Code with Anthropic's installer when no AI CLI is found (MEDSKILL_PANDA_NO_CLAUDE=1 skips it).
            & $py[0] @rest -B (Join-Path (Join-Path $dest 'studio') 'install_cli.py')
        } catch { Write-Host 'Could not install PyMuPDF; Studio can install it from the Setup page.' }
        $ErrorActionPreference = $saved
    } else {
        Write-Host 'Python 3.9+ not found yet: Studio will offer to install it, then PyMuPDF from the Setup page.'
    }

    $launcher = Join-Path $dest 'Start Medskill Panda.bat'
    if ($onWindows) {
        $icon = Join-Path (Join-Path $dest 'assets') 'panda.ico'
        try { New-PandaIcon (Join-Path (Join-Path $dest 'assets') 'logo.png') $icon } catch { $icon = $null }
        $shell = New-Object -ComObject WScript.Shell
        $places = @([Environment]::GetFolderPath('Programs'), [Environment]::GetFolderPath('Desktop'))
        foreach ($folder in $places) {
            if (-not $folder) { continue }
            try {
                $lnk = $shell.CreateShortcut((Join-Path $folder "$appName.lnk"))
                $lnk.TargetPath = $launcher
                $lnk.WorkingDirectory = $dest
                $lnk.Description = 'Start Medskill Panda Studio'
                if ($icon) { $lnk.IconLocation = "$icon,0" }
                $lnk.Save()
            } catch { Write-Host "Could not create a shortcut in $folder" }
        }
        Write-Host "Added `"$appName`" to the Start menu and the desktop."
    }

    if ($env:MEDSKILL_PANDA_NO_START -eq '1') {
        Write-Host "Start it later from the Start menu, or run: `"$launcher`""
        return
    }
    if (-not $onWindows) { Write-Host 'Not on Windows: start Studio with install.sh instead.'; return }
    Write-Host 'Starting Studio...'
    Start-Process -FilePath $launcher -WorkingDirectory $dest
}

try { Install-MedskillPanda } catch { Write-Host "Medskill Panda: $($_.Exception.Message)" -ForegroundColor Red }
