# Contributing to spotdlplus

Thank you for considering a contribution.

## Before you start

This project is an experimental Python/Tkinter application. Some functionality, especially playlist synchronization, is incomplete. Please check the README and existing issues before investing significant time in a change.

## How to contribute

1. Open an issue to describe a bug or propose a substantial change.
2. Keep pull requests focused and explain the problem they solve.
3. Include clear steps to test the change.
4. Update the README when behavior, requirements, or setup instructions change.
5. Never include Spotify credentials, OAuth cache files, personal playlist data, or other secrets in commits, screenshots, or logs.

## Development setup

Use Python 3.10 or newer and a virtual environment:

```bash
python -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install spotipy schedule requests spotdl
```

FFmpeg must also be installed and available on your PATH.

Run the application with:

```bash
python spotdlplus.py
```

## Pull request checklist

- [ ] The change has a clear, focused purpose.
- [ ] I tested the affected behavior and described how.
- [ ] Documentation is updated where needed.
- [ ] No credentials, OAuth tokens, or personal data are included.
- [ ] Potentially destructive file operations are clearly explained and tested.

## Reporting security issues

Do not publish credentials, tokens, or exploitable security details in a public issue. Contact the maintainer privately through GitHub instead.
