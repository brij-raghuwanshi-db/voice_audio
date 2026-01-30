"""Legacy shim for backward compatibility. Prefer `python3 -m voice_audio.spec.generate_docs`."""

from voice_audio.spec.generate_docs import main  # noqa: F401

if __name__ == "__main__":
    raise SystemExit(main())


