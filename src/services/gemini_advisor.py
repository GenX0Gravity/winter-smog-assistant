"""
Compatibility Layer: Re-exports from grok_advisor
Directs all advisor generation to xAI Grok (grok-4.7 via openai SDK)
while maintaining backward-compatible function signatures.
"""

from src.services.grok_advisor import (
    generate_smog_plan,
    generate_fallback_plan,
    load_skills_guidance
)

__all__ = ["generate_smog_plan", "generate_fallback_plan", "load_skills_guidance"]
