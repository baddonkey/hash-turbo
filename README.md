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

## Videos

A short overview and a step-by-step training video for version 1.0.4. The links download the videos.

| Language | Overview | Training |
|---|---|---|
| English | [0:50](https://github.com/baddonkey/hash-turbo/releases/download/v1.0.4/hash-turbo-Reel.mp4) | [4:19](https://github.com/baddonkey/hash-turbo/releases/download/v1.0.4/hash-turbo-Training.mp4) |
| Deutsch | [0:59](https://github.com/baddonkey/hash-turbo/releases/download/v1.0.4/hash-turbo-Reel.de.mp4) | [5:21](https://github.com/baddonkey/hash-turbo/releases/download/v1.0.4/hash-turbo-Training.de.mp4) |
| Français | [0:48](https://github.com/baddonkey/hash-turbo/releases/download/v1.0.4/hash-turbo-Reel.fr.mp4) | [4:18](https://github.com/baddonkey/hash-turbo/releases/download/v1.0.4/hash-turbo-Training.fr.mp4) |
| Italiano | [0:50](https://github.com/baddonkey/hash-turbo/releases/download/v1.0.4/hash-turbo-Reel.it.mp4) | [4:19](https://github.com/baddonkey/hash-turbo/releases/download/v1.0.4/hash-turbo-Training.it.mp4) |
| Rumantsch | [1:03](https://github.com/baddonkey/hash-turbo/releases/download/v1.0.4/hash-turbo-Reel.rm.mp4) | [5:24](https://github.com/baddonkey/hash-turbo/releases/download/v1.0.4/hash-turbo-Training.rm.mp4) |

The Rumantsch videos have captions and music, but no voice.

## Development

```bash
uv sync --locked --extra dev
uv run --no-sync pytest
```

See the [release guide](docs/releasing.md) for patch, minor, and major releases on Windows, macOS, and Linux.

## License

[MIT](LICENSE) · [Third-party licenses](THIRD-PARTY-LICENSES.md)
