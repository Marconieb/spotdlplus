# spotdlplus

A small Python desktop application for selecting Spotify playlists and downloading their tracks with [spotDL](https://github.com/spotDL/spotify-downloader).

> **Project status: experimental.** This repository currently contains an early, single-file implementation. Playlist download is implemented; playlist synchronization is incomplete and should not be relied on for managing or deleting files.

## What it does

- Connects to a Spotify account using the Spotify Web API and Spotipy.
- Lists the account's playlists, including private and collaborative playlists when the granted scopes permit it.
- Lets the user select playlists in a Tkinter desktop interface.
- Downloads selected playlists through the `spotdl` command-line tool.
- Stores playlist state locally for future synchronization work.

## Current limitations

Please read these before using the application:

- The synchronization path is unfinished: new-track downloads are currently placeholders.
- The removal path has not been validated and may behave incorrectly. Do not use it with files you cannot restore.
- Spotify credentials are written to `config.json` as plain text. Keep this file private and never commit or share it.
- The current implementation is a prototype, not a production-ready playlist backup or synchronization tool.
- The checked-in executable is a Windows build. Running from source may be possible on other platforms, but is not currently documented or tested.

## Requirements

- Windows for the prebuilt executable.
- Python 3.10 or newer to run from source.
- A Spotify account and an application created in the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard).
- spotDL and FFmpeg. The application currently attempts to install/check these at startup.

## Run from source

1. Clone this repository:

   ```bash
   git clone https://github.com/Marconieb/spotdlplus.git
   cd spotdlplus
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\\Scripts\\Activate.ps1
   ```

3. Install the Python dependencies:

   ```bash
   python -m pip install spotipy schedule requests spotdl
   ```

4. Install FFmpeg and make sure it is available on your `PATH`.

5. Start the application:

   ```bash
   python spotdlplus.py
   ```

At first launch, enter your Spotify Client ID and Client Secret in the application. The app uses the local redirect URI `http://127.0.0.1:8888/callback`; configure the matching redirect URI in your Spotify Developer Dashboard if required by your Spotify app settings.

## Data and privacy

The application stores configuration and playlist state in local JSON files. In the current implementation, credentials are not encrypted. Do not upload `config.json`, OAuth cache files, or personal playlist data to GitHub or share them publicly. Revoke and regenerate your Spotify app secret if it is exposed.

## Contributing

Bug reports, documentation improvements, and tested fixes are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

When reporting a bug, include:
- Operating system and Python version.
- Steps to reproduce the issue.
- Expected and actual behavior.
- Relevant logs with credentials and personal data removed.

## License

This project is distributed under the [GNU General Public License v3.0](LICENSE).

## Disclaimer

This is an independent community project and is not affiliated with, endorsed by, or sponsored by Spotify or spotDL. Use of Spotify and spotDL is subject to their respective terms and policies.
