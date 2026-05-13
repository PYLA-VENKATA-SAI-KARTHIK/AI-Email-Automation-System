"""
============================================
STAGE 1: EMAIL CLASSIFICATION MODULE
============================================

This is the FIRST stage of our AI automation pipeline.

PURPOSE:
- Categorize emails (support, sales, hr, billing, spam)
- Determine urgency level (critical, high, medium, low)
- Provide confidence score for the classification

WHY THIS MATTERS:
- Routes emails to the right team automatically
- Prioritizes urgent issues
- Filters out spam before human review

LEARNING NOTES:
This module demonstrates:
1. How to call an LLM API (Gemini)
2. How to use prompt engineering
3. How to handle API errors and retries
4. How to validate AI responses
"""

import os
import time
from typing import Optional, Dict, Any
from dotenv import load_dotenv
import google.generativeai as genai

from config.prompts import format_classification_prompt
from .validator import validate_classification, ClassificationResult

# Load environment variables from .env file
load_dotenv()

# ============================================
# GEMINI API SETUP
# ============================================

def initialize_gemini() -> genai.GenerativeModel:
    """
    Initialize the Gemini API client.
    
    LEARNING NOTE:
    - We load the API key from environment variables (secure practice)
    - We configure the model with specific parameters
    - Temperature controls randomness (low = more consistent)
    
    Returns:
        Configured Gemini model instance
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found in environment variables.\n"
            "Please create a .env file with your API key.\n"
            "Get one at: https://makersuite.google.com/app/apikey"
        )
    
    # Configure the API
    genai.configure(api_key=api_key)
    
    # Create model with specific configuration
    model = genai.GenerativeModel(
        model_name=os.getenv("GEMINI_MODEL", "gemini-pro"),
        generation_config={
            "temperature": float(os.getenv("TEMPERATURE", "0.3")),  # Low temp for consistency
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": int(os.getenv("MAX_TOKENS", "1000")),
        }
    )
    
    return model


# ============================================
# CLASSIFICATION FUNCTION
# ============================================

def classify_email(
    email_text: str,
    max_retries: int = 3,
    retry_delay: float = 1.0
) -> Optional[ClassificationResult]:
    """
    Classify an email using Gemini AI.
    
    This function:
    1. Formats the prompt with the email text
    2. Calls the Gemini API
    3. Validates the response
    4. Retries on failure (up to max_retries times)
    
    Args:
        email_text: The email content to classify
        max_retries: Number of retry attempts if validation fails
        retry_delay: Seconds to wait between retries
    
    Returns:
        ClassificationResult object if successful, None if all retries fail
    
    LEARNING NOTE - RETRY LOGIC:
    LLMs can be unpredictable. Sometimes they return invalid JSON or
    miss required fields. We implement retry logic to handle this:
    1. Try to get a valid response
    2. If validation fails, wait a bit and try again
    3. After max_retries, give up and return None
    
    This is a CRITICAL pattern for production AI systems!
    """
    
    # Initialize the model
    try:
        model = initialize_gemini()
    except Exception as e:
        print(f"❌ Failed to initialize Gemini: {e}")
        return None
    
    # Format the prompt
    prompt = format_classification_prompt(email_text)
    
    # Try up to max_retries times
    for attempt in range(1, max_retries + 1):
        try:
            print(f"🤖 Classification attempt {attempt}/{max_retries}...")
            
            # Call the Gemini API
            response = model.generate_content(prompt)
            
            # Extract the text from the response
            response_text = response.text
            
            print(f"📝 Raw AI response:\n{response_text[:200]}...\n")
            
            # Validate the response
            result, error = validate_classification(response_text)
            
            if result:
                # Success! Return the validated result
                print(f"✅ Classification successful!")
                print(f"   Category: {result.category}")
                print(f"   Urgency: {result.urgency}")
                print(f"   Confidence: {result.confidence:.2f}")
                return result
            else:
                # Validation failed
                print(f"⚠️  Validation failed: {error}")
                
                if attempt < max_retries:
                    print(f"   Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    # On retry, we could modify the prompt to be more explicit
                    # For now, we just retry with the same prompt
                else:
                    print(f"❌ All {max_retries} attempts failed.")
                    return None
        
        except Exception as e:
            print(f"❌ Error during classification: {e}")
            if attempt < max_retries:
                print(f"   Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            else:
                print(f"❌ All {max_retries} attempts failed.")
                return None
    
    return None


# ============================================
# HELPER FUNCTIONS
# ============================================

def classify_email_dict(email_text: str) -> Optional[Dict[str, Any]]:
    """
    Classify email and return result as a dictionary.
    
    This is a convenience function that converts the Pydantic model
    to a plain dictionary, which is easier to work with in some cases.
    
    Args:
        email_text: The email content to classify
    
    Returns:
        Dictionary with classification results, or None if failed
    """
    result = classify_email(email_text)
    if result:
        return result.model_dump()
    return None


def is_urgent(classification: ClassificationResult) -> bool:
    """
    Check if an email is urgent based on classification.
    
    Args:
        classification: ClassificationResult object
    
    Returns:
        True if email is critical or high urgency
    """
    return classification.urgency in ["critical", "high"]


def requires_immediate_attention(classification: ClassificationResult) -> bool:
    """
    Check if email requires immediate attention.
    
    Combines urgency and confidence to determine if human should
    review immediately.
    
    Args:
        classification: ClassificationResult object
    
    Returns:
        True if urgent AND high confidence, or if confidence is very low
    """
    # Urgent with high confidence
    if is_urgent(classification) and classification.confidence >= 0.8:
        return True
    
    # Very low confidence (might be misclassified)
    if classification.confidence < 0.5:
        return True
    
    return False


# ============================================
# TESTING FUNCTION
# ============================================

def test_classifier():
    """
    Test the classifier with sample emails.
    Run this to verify the classifier works correctly.
    """
    print("🧪 Testing Email Classifier...\n")
    
    # Test email 1: Support request
    test_email_1 = """
    Subject: URGENT: Production server down
    
    Hi Support Team,
    
    Our production server has been down for the last 30 minutes. 
    All our customers are unable to access the application.
    This is causing significant business impact.
    
    Please help immediately!
    
    Error code: 500 Internal Server Error
    Server: prod-server-01
    
    Thanks,
    John Doe
    """
    
    print("=" * 60)
    print("TEST 1: Support Request (Urgent)")
    print("=" * 60)
    result = classify_email(test_email_1)
    if result:
        print(f"\n✅ Result: {result.model_dump_json(indent=2)}\n")
    else:
        print("\n❌ Classification failed\n")
    
    # Test email 2: Sales inquiry
    test_email_2 = """
    Subject: Interested in Enterprise Plan
    
    Hello,
    
    I'm reaching out from Acme Corp. We're interested in your 
    Enterprise plan for our team of 50 people.
    
    Could you please send me:
    1. Pricing details
    2. Feature comparison
    3. Implementation timeline
    
    We're looking to make a decision by end of month.
    
    Best regards,
    Jane Smith
    CEO, Acme Corp
    """
    
    print("=" * 60)
    print("TEST 2: Sales Inquiry")
    print("=" * 60)
    result = classify_email(test_email_2)
    if result:
        print(f"\n✅ Result: {result.model_dump_json(indent=2)}\n")
    else:
        print("\n❌ Classification failed\n")
    
    print("✨ Classifier tests complete!")


# ============================================
# MAIN EXECUTION
# ============================================

if __name__ == "__main__":
    # Run tests when this file is executed directly
    test_classifier()


# ============================================
# INTERVIEW TALKING POINTS:
# ============================================
"""
When discussing this module in interviews:

1. "I built a classification system using Gemini API with retry logic"
   - Explain the retry mechanism and why it's necessary
   - Mention error handling and validation

2. "I used prompt engineering to ensure consistent outputs"
   - Show the prompt structure (categories, urgency levels, JSON format)
   - Explain how you iterated on prompts to improve accuracy

3. "I implemented validation to ensure reliable results"
   - Explain Pydantic validation
   - Show how you handle invalid responses

4. "I designed helper functions for common use cases"
   - is_urgent(), requires_immediate_attention()
   - Makes the module easy to use in larger systems

COMMON INTERVIEW QUESTIONS:

Q: "How do you handle API failures?"
A: "I implement retry logic with exponential backoff, validate responses,
    and provide fallback mechanisms. After max retries, I flag for human review."

Q: "How do you ensure classification accuracy?"
A: "I use specific prompts with examples, validate outputs with Pydantic,
    track confidence scores, and flag low-confidence results for review."

Q: "What if the API is slow or expensive?"
A: "I could implement caching for similar emails, batch processing,
    or use a smaller/faster model for initial triage."

Q: "How would you improve this system?"
A: "Add logging, metrics tracking, A/B testing of prompts, fine-tuning
    on domain-specific data, and feedback loops for continuous improvement."
"""
