"""Legacy shim for backward compatibility. Prefer `voice_audio.spec.feature_spec`."""

from voice_audio.spec.feature_spec import (  # noqa: F401
    FeatureDef,
    ml_only_fields_to_defer,
    non_ml_feature_defs,
)

__all__ = ["FeatureDef", "ml_only_fields_to_defer", "non_ml_feature_defs"]


