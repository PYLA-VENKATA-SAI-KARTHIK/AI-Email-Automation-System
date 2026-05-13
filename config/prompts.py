"""
============================================
PROMPT ENGINEERING - THE HEART OF AI AUTOMATION
============================================

This file contains all AI prompts used in the system.
Centralizing prompts makes them easy to:
1. Update and improve
2. Version control
3. A/B test different versions
4. Maintain consistency

PROMPT ENGINEERING PRINCIPLES:
1. Be specific and clear
2. Provide examples (few-shot learning)
3. Define output format explicitly
4. Handle edge cases
5. Use consistent terminology
"""

# ============================================
# STAGE 1: CLASSIFICATION PROMPTS
# ============================================

CLASSIFICATION_PROMPT = """You are an expert email classifier for a business automation system.

Your task: Analyze the email and classify it into the correct category with urgency level.

CATEGORIES (choose exactly one):
- support: Technical issues, bugs, help requests, troubleshooting
- sales: Product inquiries, pricing questions, demo requests, purchase intent
- hr: Job applications, employee questions, internal HR matters
- billing: Payment issues, invoices, refunds, subscription questions
- spam: Promotional content, irrelevant messages, suspicious emails

URGENCY LEVELS (choose exactly one):
- critical: System down, security breach, urgent deadline (< 2 hours)
- high: Important customer issue, time-sensitive request (< 24 hours)
- medium: Standard request, normal priority (< 3 days)
- low: General inquiry, no deadline, informational

CONFIDENCE SCORE:
- Provide a confidence score between 0.0 and 1.0
- 0.9-1.0: Very confident
- 0.7-0.89: Confident
- 0.5-0.69: Somewhat confident
- < 0.5: Uncertain (flag for human review)

EMAIL TO CLASSIFY:
{email_text}

OUTPUT FORMAT (JSON only, no other text):
{{
  "category": "support",
  "urgency": "high",
  "confidence": 0.95,
  "reasoning": "Brief explanation of classification decision"
}}

IMPORTANT:
- Return ONLY valid JSON, no markdown, no explanations outside JSON
- If uncertain, set confidence < 0.7 and explain in reasoning
- Consider context clues: tone, keywords, sender intent
"""

# ============================================
# STAGE 2: SUMMARIZATION PROMPTS
# ============================================

SUMMARIZATION_PROMPT = """You are an expert at extracting key information from emails and documents.

Your task: Create a concise summary that captures the essential information.

GUIDELINES:
1. Summary should be 2-3 sentences maximum
2. Focus on: WHO, WHAT, WHEN, WHY (if mentioned)
3. Extract 3-5 key points as bullet points
4. Identify any action items or requests
5. Note any deadlines or time-sensitive information

CONTEXT FROM CLASSIFICATION:
Category: {category}
Urgency: {urgency}

EMAIL TO SUMMARIZE:
{email_text}

OUTPUT FORMAT (JSON only):
{{
  "summary": "2-3 sentence overview of the email",
  "key_points": [
    "First important point",
    "Second important point",
    "Third important point"
  ],
  "action_items": [
    "What needs to be done (if any)"
  ],
  "deadline": "YYYY-MM-DD or null if no deadline mentioned"
}}

IMPORTANT:
- Keep summary concise but informative
- Key points should be specific, not generic
- If no action items, return empty array []
- If no deadline, use null
"""

# ============================================
# STAGE 3: ENTITY EXTRACTION PROMPTS
# ============================================

ENTITY_EXTRACTION_PROMPT = """You are an expert at extracting structured data from unstructured text.

Your task: Identify and extract all relevant entities from the email.

ENTITIES TO EXTRACT:
1. PEOPLE: Names of customers, employees, contacts
2. ORGANIZATIONS: Company names, departments
3. DATES: Any dates mentioned (format: YYYY-MM-DD)
4. AMOUNTS: Money, quantities, numbers with units
5. IDS: Ticket numbers, order IDs, reference numbers
6. CONTACT: Email addresses, phone numbers
7. LOCATIONS: Addresses, cities, countries

EMAIL TEXT:
{email_text}

OUTPUT FORMAT (JSON only):
{{
  "people": [
    {{"name": "John Doe", "role": "customer"}}
  ],
  "organizations": ["Acme Corp", "Tech Support Dept"],
  "dates": [
    {{"date": "2024-01-15", "context": "deadline for response"}}
  ],
  "amounts": [
    {{"value": 500, "currency": "USD", "context": "refund amount"}}
  ],
  "ids": [
    {{"type": "ticket", "value": "T-12345"}}
  ],
  "contact_info": {{
    "emails": ["customer@example.com"],
    "phones": ["+1-555-0123"]
  }},
  "locations": ["New York, NY"]
}}

IMPORTANT:
- If an entity type is not found, use empty array [] or empty object {{}}
- Extract ALL instances of each entity type
- Preserve original formatting for IDs and reference numbers
- For dates, convert to YYYY-MM-DD format
- Include context for amounts and dates when relevant
"""

# ============================================
# STAGE 4: ROUTING PROMPTS
# ============================================

ROUTING_PROMPT = """You are an intelligent routing system that assigns emails to the right team and priority.

Your task: Based on all the information gathered, decide who should handle this email and with what priority.

AVAILABLE TEAMS:
- tech_support: Technical issues, bugs, system problems
- customer_success: Account management, onboarding, training
- sales_team: New sales, demos, pricing inquiries
- billing_team: Payments, invoices, refunds
- hr_team: Recruitment, employee matters
- management: Escalations, complaints, legal issues

PRIORITY LEVELS:
- 1 (Highest): Critical issues, VIP customers, legal matters
- 2 (High): Important customers, time-sensitive requests
- 3 (Medium): Standard requests, normal priority
- 4 (Low): General inquiries, informational requests

CONTEXT:
Classification: {category} (Urgency: {urgency})
Summary: {summary}
Key Entities: {entities}

ROUTING RULES:
1. Critical urgency → Priority 1
2. High urgency → Priority 2
3. VIP customers → Priority 1 or 2
4. Legal/compliance keywords → Route to management
5. Multiple teams needed → Assign primary + secondary

OUTPUT FORMAT (JSON only):
{{
  "primary_team": "tech_support",
  "secondary_team": "customer_success",
  "priority": 2,
  "estimated_response_time": "2 hours",
  "requires_escalation": false,
  "routing_reasoning": "Brief explanation of routing decision",
  "suggested_actions": [
    "Check system logs",
    "Contact customer within 2 hours"
  ]
}}

IMPORTANT:
- Always assign a primary_team
- secondary_team can be null if not needed
- Priority must be 1, 2, 3, or 4
- estimated_response_time should match urgency
- Set requires_escalation to true for sensitive issues
"""

# ============================================
# ERROR HANDLING PROMPTS
# ============================================

RETRY_PROMPT = """The previous response was not valid JSON. Please try again.

REQUIREMENTS:
1. Return ONLY valid JSON
2. No markdown formatting (no ```json```)
3. No explanatory text before or after JSON
4. Follow the exact schema provided

Previous error: {error_message}

Please retry with correct format.
"""

# ============================================
# HELPER FUNCTIONS FOR PROMPT FORMATTING
# ============================================

def format_classification_prompt(email_text: str) -> str:
    """Format the classification prompt with email text."""
    return CLASSIFICATION_PROMPT.format(email_text=email_text)

def format_summarization_prompt(email_text: str, category: str, urgency: str) -> str:
    """Format the summarization prompt with context."""
    return SUMMARIZATION_PROMPT.format(
        email_text=email_text,
        category=category,
        urgency=urgency
    )

def format_entity_extraction_prompt(email_text: str) -> str:
    """Format the entity extraction prompt."""
    return ENTITY_EXTRACTION_PROMPT.format(email_text=email_text)

def format_routing_prompt(category: str, urgency: str, summary: str, entities: str) -> str:
    """Format the routing prompt with all context."""
    return ROUTING_PROMPT.format(
        category=category,
        urgency=urgency,
        summary=summary,
        entities=entities
    )

# ============================================
# PROMPT ENGINEERING TIPS FOR INTERVIEWS:
# ============================================
"""
When discussing prompts in interviews, mention:

1. SPECIFICITY: "I made prompts very specific with exact categories and formats"
2. EXAMPLES: "I provided clear examples of expected outputs"
3. CONSTRAINTS: "I added constraints like 'JSON only, no markdown'"
4. CONTEXT: "Each stage uses context from previous stages (prompt chaining)"
5. ERROR HANDLING: "I built retry logic for invalid responses"
6. ITERATION: "I tested and refined prompts based on real outputs"

COMMON INTERVIEW QUESTIONS:
Q: "How did you ensure consistent AI outputs?"
A: "I used structured prompts with explicit JSON schemas and validation"

Q: "What if the AI returns invalid data?"
A: "I implemented retry logic with clearer instructions and schema validation"

Q: "How did you improve prompt quality?"
A: "I tested with edge cases, analyzed failures, and iteratively refined prompts"
"""
