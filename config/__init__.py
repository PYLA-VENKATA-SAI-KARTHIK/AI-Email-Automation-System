"""
Configuration package for AI Email Automation System.

This package contains all configuration files including prompts.
"""

from .prompts import (
    format_classification_prompt,
    format_summarization_prompt,
    format_entity_extraction_prompt,
    format_routing_prompt,
)

__all__ = [
    'format_classification_prompt',
    'format_summarization_prompt',
    'format_entity_extraction_prompt',
    'format_routing_prompt',
]
