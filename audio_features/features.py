"""Legacy shim for backward compatibility. Prefer `voice_audio.extraction.extract`."""

from voice_audio.extraction.extract import (  # noqa: F401
    ExtractConfig,
    dumps_json,
    extract_non_ml_features,
)

__all__ = ["ExtractConfig", "dumps_json", "extract_non_ml_features"]


