"""
Source package for AI Email Automation System.

This package contains all the core modules for processing emails.
"""

from .validator import (
    validate_classification,
    validate_summarization,
    validate_entity_extraction,
    validate_routing,
)

__all__ = [
    'validate_classification',
    'validate_summarization',
    'validate_entity_extraction',
    'validate_routing',
]
