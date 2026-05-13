"""
============================================
STAGE 4: ROUTING & DECISION MODULE
============================================

This is the FOURTH and FINAL stage of our AI automation pipeline.

PURPOSE:
- Decide which team should handle the email
- Assign priority level (1-4)
- Estimate response time
- Determine if escalation is needed
- Suggest specific actions to take

WHY THIS MATTERS:
- Ensures emails reach the right team automatically
- Prioritizes urgent issues
- Provides actionable recommendations
- Completes the automation loop

LEARNING NOTES:
This module demonstrates:
1. Decision-making based on multiple inputs (prompt chaining)
2. Business logic implementation with AI
3. How to combine all previous stages into actionable output
4. The final step that enables full automation
"""

import os
import time
import json
from typing import Optional, Dict, Any
from dotenv import load_dotenv
import google.generativeai as genai

from config.prompts import format_routing_prompt
from .validator import (
    validate_routing,
    RoutingResult,
    ClassificationResult,
    SummarizationResult,
    EntityExtractionResult
)

# Load environment variables
load_dotenv()


def initialize_gemini() -> genai.GenerativeModel:
    """Initialize the Gemini API client."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found in environment variables.\n"
            "Please create a .env file with your API key."
        )
    
    genai.configure(api_key=api_key)
    
    model = genai.GenerativeModel(
        model_name=os.getenv("GEMINI_MODEL", "gemini-pro"),
        generation_config={
            "temperature": 0.2,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": int(os.getenv("MAX_TOKENS", "1000")),
        }
    )
    
    return model


def route_email(
    classification: ClassificationResult,
    summary: SummarizationResult,
    entities: EntityExtractionResult,
    max_retries: int = 3,
    retry_delay: float = 1.0
) -> Optional[RoutingResult]:
    """Route an email to the appropriate team with priority."""
    
    try:
        model = initialize_gemini()
    except Exception as e:
        print(f"❌ Failed to initialize Gemini: {e}")
        return None
    
    prompt = format_routing_prompt(
        category=classification.category,
        urgency=classification.urgency,
        summary=summary.summary,
        entities=json.dumps(entities.model_dump(), indent=2)
    )
    
    for attempt in range(1, max_retries + 1):
        try:
            print(f"🎯 Routing attempt {attempt}/{max_retries}...")
            
            response = model.generate_content(prompt)
            response_text = response.text
            
            print(f"📋 Raw AI response:\n{response_text[:200]}...\n")
            
            result, error = validate_routing(response_text)
            
            if result:
                print(f"✅ Routing successful!")
                print(f"   Primary Team: {result.primary_team}")
                if result.secondary_team:
                    print(f"   Secondary Team: {result.secondary_team}")
                print(f"   Priority: {result.priority}")
                print(f"   Response Time: {result.estimated_response_time}")
                print(f"   Escalation Needed: {result.requires_escalation}")
                return result
            else:
                print(f"⚠️  Validation failed: {error}")
                
                if attempt < max_retries:
                    print(f"   Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                else:
                    print(f"❌ All {max_retries} attempts failed.")
                    return None
        
        except Exception as e:
            print(f"❌ Error during routing: {e}")
            if attempt < max_retries:
                print(f"   Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            else:
                print(f"❌ All {max_retries} attempts failed.")
                return None
    
    return None


def create_ticket_data(
    routing: RoutingResult,
    classification: ClassificationResult,
    summary: SummarizationResult,
    entities: EntityExtractionResult
) -> Dict[str, Any]:
    """Create structured ticket data for integration with ticketing systems."""
    
    primary_contact = None
    if entities.people:
        primary_contact = entities.people[0].get('name', 'Unknown')
    
    customer_email = None
    if entities.contact_info.get('emails'):
        customer_email = entities.contact_info['emails'][0]
    
    ticket_data = {
        "subject": f"[{classification.category.upper()}] {summary.summary[:100]}",
        "description": summary.summary,
        "category": classification.category,
        "urgency": classification.urgency,
        "assigned_team": routing.primary_team,
        "priority": routing.priority,
        "requires_escalation": routing.requires_escalation,
        "customer_name": primary_contact,
        "customer_email": customer_email,
        "key_points": summary.key_points,
        "action_items": summary.action_items,
        "deadline": summary.deadline,
        "extracted_entities": entities.model_dump(),
        "suggested_actions": routing.suggested_actions,
        "estimated_response_time": routing.estimated_response_time,
        "classification_confidence": classification.confidence,
    }
    
    return ticket_data


if __name__ == "__main__":
    print("🧪 Testing Router...")
    print("Run 'python main.py' to test the complete pipeline")
