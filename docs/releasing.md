# Releasing hash-turbo

Use the same version and Git tag for Windows, macOS, and Linux. Windows ships an MSI, macOS ships a DMG, and Linux installs from the tagged source archive. The GitHub Actions workflows run the tests and build the installers; they do not publish releases.

## 1. Prepare the version

Start from an up-to-date `main` with a clean working tree. Read `__version__` in [`src/hash_turbo/__init__.py`](../src/hash_turbo/__init__.py) and choose the bump:

| Bump | Use for | Example from `1.2.3` |
| --- | --- | --- |
| Patch | Backward-compatible fixes | `1.2.4` |
| Minor | Backward-compatible features | `1.3.0` |
| Major | Breaking changes | `2.0.0` |

Edit `__version__`. The package reads it dynamically, so do not edit `pyproject.toml` for the bump. Refresh the lockfile and run the tests:

```bash
uv lock
uv sync --locked --extra dev
uv run --no-sync pytest -x --tb=short
```

Run the Windows build below once to regenerate [`version_info.py`](../version_info.py). Do not edit that file by hand. Commit the version change, regenerated Windows metadata, and `uv.lock` if it changed. Merge the release commit and use that exact commit on every build machine.

## 2. Build and smoke-test each platform

The [Installers workflow](../.github/workflows/installers.yml) builds the MSI and the universal DMG. It updates the latest release with the MSI on Windows, and starts the app from the DMG on Apple Silicon and Intel. Run it for the merged release commit, and download both files:

```bash
gh workflow run installers.yml --ref main
gh run download <run-id> --dir dist
```

Still install both by hand before publishing. To build locally instead, follow the steps below.

Run from the root of the release checkout on the target OS. Stop if a build or smoke test fails.

### Windows

Use PowerShell 7, the .NET SDK, and WiX Toolset v4 or later on `PATH` and its UI extension (`dotnet tool install --global wix --version 6.0.2` and `wix extension add --global WixToolset.UI.wixext/6.0.2` if needed).

```powershell
uv sync --locked --extra dev
uv run --no-sync pwsh -File .\scripts\build_windows.ps1
```

The MSI is 64-bit (x64). Install `dist\hash-turbo-<version>-windows.msi`, then check `hash-turbo --version` in a new terminal and open the GUI.

### macOS

Install the Xcode Command Line Tools. The default `universal2` build needs a universal2 Python and compatible dependencies. If separate platform builds are needed, run the script with `--arch arm64` on Apple Silicon and `--arch x86_64` on Intel.

```bash
uv sync --locked --extra dev
uv run --no-sync bash scripts/build_macos.sh
```

Open `dist/hash-turbo-<version>-macos-<arch>.dmg`, install the app, and test the GUI and CLI. Test a universal build on both architectures. The script signs ad hoc by default. `--sign "Developer ID Application: Your Name (TEAMID)"` uses a Developer ID identity, but the script does not notarize the result.

### Linux

There is no Linux installer or native build script. Test a clean source checkout on Linux with Python 3.11+ and the system libraries required by Qt:

```bash
uv sync --locked --extra dev
uv run --no-sync pytest -x --tb=short
uv run --no-sync hash-turbo --version
uv run --no-sync hash-turbo gui
```

The GitHub release's **Source code** archive is the Linux download. Users can run `python -m pip install -e .` in a virtual environment from the extracted archive.

## 3. Publish one GitHub release

After all checks pass, push the version tag for the tested commit. Use `gh auth login` and create a draft release once. For example, for `1.2.4`:

```bash
git tag v1.2.4
git push origin v1.2.4
gh release create v1.2.4 --verify-tag --draft --title "v1.2.4" --generate-notes
```

Attach the MSI from Windows and the DMG from macOS to that same draft:

```powershell
gh release upload v1.2.4 .\dist\hash-turbo-1.2.4-windows.msi
```

```bash
bash scripts/release_macos.sh
```

For separate macOS builds, rerun the upload script with `--arch arm64` and `--arch x86_64` for the respective DMGs. The script clears extended attributes and replaces any asset with the same name. GitHub generates the source archives from the tag; there is no separate Linux asset to upload.

Confirm the notes, tag, and assets in the draft, then publish it on GitHub.
