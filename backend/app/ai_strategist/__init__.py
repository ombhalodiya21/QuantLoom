"""QuantLoom Phase 8 Stage 3: Dual-mode AI Quantitative Strategy Synthesizer & 4-Gate Validator."""

from .llm import LLMGenerationError, LLMProvider, generate_strategy_via_llm
from .synthesizer import (
    StrategyCandidate,
    StrategyFamily,
    infer_strategy_family,
    synthesize_candidates,
)
from .validator import GateCheck, ValidationReport, WindowResult, run_validation_pipeline

__all__ = [
    "GateCheck",
    "LLMGenerationError",
    "LLMProvider",
    "StrategyCandidate",
    "StrategyFamily",
    "ValidationReport",
    "WindowResult",
    "generate_strategy_via_llm",
    "infer_strategy_family",
    "run_validation_pipeline",
    "synthesize_candidates",
]
