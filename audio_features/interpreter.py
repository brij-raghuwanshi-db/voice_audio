"""Legacy shim for backward compatibility. Prefer `voice_audio.interpretation.rules`."""

from voice_audio.interpretation.rules import (  # noqa: F401
    Finding,
    UrgencyAssessment,
    findings_to_markdown,
    interpret_features,
)

__all__ = ["Finding", "UrgencyAssessment", "findings_to_markdown", "interpret_features"]


