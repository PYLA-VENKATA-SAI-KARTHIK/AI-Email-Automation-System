"""
============================================
JSON SCHEMA VALIDATION MODULE
============================================

This module ensures AI outputs are structured correctly.
It's CRITICAL because LLMs can be unpredictable!

WHY VALIDATION MATTERS:
1. LLMs sometimes return markdown instead of pure JSON
2. Field names might be slightly different
3. Data types might be wrong (string instead of number)
4. Required fields might be missing

VALIDATION STRATEGY:
1. Try to parse JSON
2. Check all required fields exist
3. Validate data types
4. Provide helpful error messages for retry
"""

import json
import re
from typing import Dict, Any, Optional, List, Type, TypeVar
from pydantic import BaseModel, Field, field_validator, ValidationError
from enum import Enum

# Type variable for generic validation
T = TypeVar('T', bound=BaseModel)

# ============================================
# ENUMS FOR VALID VALUES
# ============================================

class EmailCategory(str, Enum):
    """Valid email categories."""
    SUPPORT = "support"
    SALES = "sales"
    HR = "hr"
    BILLING = "billing"
    SPAM = "spam"

class UrgencyLevel(str, Enum):
    """Valid urgency levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class Team(str, Enum):
    """Valid team assignments."""
    TECH_SUPPORT = "tech_support"
    CUSTOMER_SUCCESS = "customer_success"
    SALES_TEAM = "sales_team"
    BILLING_TEAM = "billing_team"
    HR_TEAM = "hr_team"
    MANAGEMENT = "management"

# ============================================
# PYDANTIC MODELS (SCHEMAS)
# ============================================

class ClassificationResult(BaseModel):
    """
    Schema for Stage 1: Classification output.
    
    Pydantic automatically validates:
    - category is one of the valid EmailCategory values
    - urgency is one of the valid UrgencyLevel values
    - confidence is a float between 0 and 1
    - reasoning is a non-empty string
    """
    category: EmailCategory
    urgency: UrgencyLevel
    confidence: float = Field(ge=0.0, le=1.0)  # ge = greater or equal, le = less or equal
    reasoning: str = Field(min_length=10)  # At least 10 characters
    
    @field_validator('confidence')
    @classmethod
    def confidence_must_be_reasonable(cls, v):
        """Custom validator: warn if confidence is too low."""
        if v < 0.5:
            print(f"⚠️  Warning: Low confidence score ({v}). Consider human review.")
        return v
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True  # Convert enums to their string values


class SummarizationResult(BaseModel):
    """
    Schema for Stage 2: Summarization output.
    """
    summary: str = Field(min_length=20, max_length=500)
    key_points: List[str] = Field(default_factory=list)
    action_items: List[str] = Field(default_factory=list)  # Can be empty
    deadline: Optional[str] = None  # Can be null
    
    @field_validator('deadline')
    @classmethod
    def validate_deadline_format(cls, v):
        """Ensure deadline is in YYYY-MM-DD format if provided."""
        if v is not None and v != "":
            # Simple regex for YYYY-MM-DD
            if not re.match(r'^\d{4}-\d{2}-\d{2}$', v):
                raise ValueError(f"Deadline must be in YYYY-MM-DD format, got: {v}")
        return v


class EntityExtractionResult(BaseModel):
    """
    Schema for Stage 3: Entity extraction output.
    """
    people: List[Dict[str, str]] = []
    organizations: List[str] = []
    dates: List[Dict[str, str]] = []
    amounts: List[Dict[str, Any]] = []
    ids: List[Dict[str, str]] = []
    contact_info: Dict[str, List[str]] = Field(default_factory=lambda: {"emails": [], "phones": []})
    locations: List[str] = []


class RoutingResult(BaseModel):
    """
    Schema for Stage 4: Routing decision output.
    """
    primary_team: Team
    secondary_team: Optional[Team] = None
    priority: int = Field(ge=1, le=4)  # Must be 1, 2, 3, or 4
    estimated_response_time: str
    requires_escalation: bool = False
    routing_reasoning: str = Field(min_length=10)
    suggested_actions: List[str] = []
    
    class Config:
        use_enum_values = True


# ============================================
# VALIDATION FUNCTIONS
# ============================================

def extract_json_from_text(text: str) -> str:
    """
    Extract JSON from text that might contain markdown or extra text.
    
    LLMs sometimes return:
    ```json
    {"key": "value"}
    ```
    
    This function extracts just the JSON part.
    """
    # Remove markdown code blocks
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    
    # Find JSON object (starts with { and ends with })
    json_match = re.search(r'\{.*\}', text, re.DOTALL)
    if json_match:
        return json_match.group(0)
    
    return text.strip()


def validate_json_response(
    response_text: str,
    schema_class: Type[T],
    stage_name: str
) -> tuple[Optional[T], Optional[str]]:
    """
    Validate AI response against a Pydantic schema.
    
    Args:
        response_text: Raw text from LLM
        schema_class: Pydantic model class (e.g., ClassificationResult)
        stage_name: Name of the stage (for error messages)
    
    Returns:
        (validated_data, error_message)
        - If successful: (data_object, None)
        - If failed: (None, error_description)
    
    LEARNING NOTE:
    This is a key function! It handles all the messy parts of working with LLMs:
    1. Extracting JSON from markdown
    2. Parsing JSON
    3. Validating against schema
    4. Providing helpful error messages
    """
    try:
        # Step 1: Extract JSON from potential markdown
        json_text = extract_json_from_text(response_text)
        
        # Step 2: Parse JSON
        try:
            data = json.loads(json_text)
        except json.JSONDecodeError as e:
            return None, f"Invalid JSON in {stage_name}: {str(e)}\nReceived: {response_text[:200]}"
        
        # Step 3: Validate against Pydantic schema
        try:
            validated = schema_class.model_validate(data)
            return validated, None
        except ValidationError as e:
            error_details = []
            for error in e.errors():
                field = " -> ".join(str(x) for x in error['loc'])
                error_details.append(f"  - {field}: {error['msg']}")
            
            error_msg = f"Validation failed in {stage_name}:\n" + "\n".join(error_details)
            return None, error_msg
    
    except Exception as e:
        return None, f"Unexpected error in {stage_name}: {str(e)}"


def validate_classification(response: str) -> tuple[Optional[ClassificationResult], Optional[str]]:
    """Validate classification stage output."""
    return validate_json_response(response, ClassificationResult, "Classification")


def validate_summarization(response: str) -> tuple[Optional[SummarizationResult], Optional[str]]:
    """Validate summarization stage output."""
    return validate_json_response(response, SummarizationResult, "Summarization")


def validate_entity_extraction(response: str) -> tuple[Optional[EntityExtractionResult], Optional[str]]:
    """Validate entity extraction stage output."""
    return validate_json_response(response, EntityExtractionResult, "Entity Extraction")


def validate_routing(response: str) -> tuple[Optional[RoutingResult], Optional[str]]:
    """Validate routing stage output."""
    return validate_json_response(response, RoutingResult, "Routing")


# ============================================
# HELPER FUNCTIONS
# ============================================

def format_validation_error_for_retry(error_message: str) -> str:
    """
    Format validation error into a prompt for LLM retry.
    
    When validation fails, we send this back to the LLM
    asking it to fix the issue.
    """
    return f"""
The previous response had validation errors:

{error_message}

Please provide a corrected response that:
1. Is valid JSON (no markdown, no extra text)
2. Contains all required fields
3. Uses correct data types
4. Follows the exact schema provided

Try again with a valid response.
"""


# ============================================
# TESTING FUNCTIONS (for development)
# ============================================

def test_validators():
    """
    Test all validators with sample data.
    Run this to ensure validators work correctly.
    """
    print("🧪 Testing Validators...\n")
    
    # Test 1: Valid classification
    valid_classification = '''
    {
        "category": "support",
        "urgency": "high",
        "confidence": 0.95,
        "reasoning": "Customer reports critical system outage affecting production"
    }
    '''
    result, error = validate_classification(valid_classification)
    print(f"✅ Classification test: {'PASSED' if result else 'FAILED'}")
    if error:
        print(f"   Error: {error}")
    
    # Test 2: Invalid classification (missing field)
    invalid_classification = '''
    {
        "category": "support",
        "urgency": "high"
    }
    '''
    result, error = validate_classification(invalid_classification)
    print(f"✅ Invalid classification test: {'PASSED' if error else 'FAILED'}")
    
    # Test 3: Classification with markdown
    markdown_classification = '''
    ```json
    {
        "category": "sales",
        "urgency": "medium",
        "confidence": 0.85,
        "reasoning": "Customer inquiring about enterprise pricing"
    }
    ```
    '''
    result, error = validate_classification(markdown_classification)
    print(f"✅ Markdown extraction test: {'PASSED' if result else 'FAILED'}")
    
    print("\n✨ Validator tests complete!")


if __name__ == "__main__":
    # Run tests when this file is executed directly
    test_validators()


# ============================================
# INTERVIEW TALKING POINTS:
# ============================================
"""
When discussing validation in interviews:

1. "I used Pydantic for schema validation to ensure type safety"
2. "I built error handling for common LLM issues like markdown formatting"
3. "I implemented retry logic with helpful error messages"
4. "I used enums to constrain outputs to valid values"
5. "I added custom validators for business logic (e.g., date format)"

COMMON QUESTIONS:
Q: "What if the AI returns invalid data?"
A: "I validate with Pydantic, extract helpful error messages, and retry with 
    clearer instructions. After 3 retries, I flag for human review."

Q: "How do you handle edge cases?"
A: "I test with various inputs, handle markdown extraction, and provide 
    default values for optional fields."
"""
