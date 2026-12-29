<p align="center"><img src="assets/logo.png" width="25%" alt="hash-turbo logo: a donkey with a hash-sign monocle"></p>

# hash-turbo

Generate and verify file checksums, or clean up existing checksum manifests. Use the desktop app for drag and drop or the CLI for scripts. Runs on Windows, Linux, and macOS.

<p align="center">
  <a href="docs/screenshots/hash-view.png"><img src="docs/screenshots/hash-view.png" width="48%" alt="Hash tab in dark mode showing generated SHA-256 checksums"></a>
  <a href="docs/screenshots/verify-view.png"><img src="docs/screenshots/verify-view.png" width="48%" alt="Verify tab in dark mode showing verification results"></a>
</p>

## Get started

- **Windows and macOS:** Download the MSI or DMG from [GitHub Releases](https://github.com/baddonkey/hash-turbo/releases/latest).
- **Linux or source install:** From an extracted release source archive or clone, run `python -m pip install -e .` in a Python 3.11+ virtual environment. There is no native Linux installer.

```bash
hash-turbo gui
hash-turbo hash downloads -r -o checksums.sha256
hash-turbo verify checksums.sha256
```

See the [user manual](docs/user-manual.md) ([PDF](docs/user-manual.pdf)) for the GUI, CLI, and manifest formats.

## Development

```bash
uv sync --locked --extra dev
uv run --no-sync pytest
```

See the [release guide](docs/releasing.md) for patch, minor, and major releases on Windows, macOS, and Linux.

## License

[MIT](LICENSE) · [Third-party licenses](THIRD-PARTY-LICENSES.md)
