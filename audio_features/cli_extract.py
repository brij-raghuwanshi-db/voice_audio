#!/usr/bin/env python3
"""Legacy shim for backward compatibility. Prefer `python3 -m voice_audio.cli.extract`."""

from voice_audio.cli.extract import main

if __name__ == "__main__":
    raise SystemExit(main())


