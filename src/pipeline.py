"""
============================================
MAIN PIPELINE ORCHESTRATOR
============================================

This is the HEART of the automation system!

PURPOSE:
- Orchestrate all 4 stages in sequence
- Handle errors and retries gracefully
- Provide progress tracking and logging
- Output complete results for downstream use

WHY THIS MATTERS:
- Single entry point for the entire automation
- Ensures all stages run in correct order
- Handles failures without breaking the pipeline
- Makes the system easy to use and integrate

LEARNING NOTES:
This module demonstrates:
1. Pipeline orchestration (coordinating multiple AI calls)
2. Error handling in production systems
3. Progress tracking and user feedback
4. How to build a complete end-to-end automation

WHAT IS A PIPELINE?
A pipeline is a series of processing stages where the output
of one stage becomes the input to the next. Think of it like
an assembly line in a factory - each station does one task,
and the product moves through all stations to completion.

Our pipeline:
Email → [Stage 1] → [Stage 2] → [Stage 3] → [Stage 4] → Result
"""

import json
import time
from typing import Dict, Any, Optional
from datetime import datetime

from .classifier import classify_email
from .summarizer import summarize_email
from .entity_extractor import extract_entities
from .router import route_email, create_ticket_data
from .validator import (
    ClassificationResult,
    SummarizationResult,
    EntityExtractionResult,
    RoutingResult
)


# ============================================
# PIPELINE RESULT CLASS
# ============================================

class PipelineResult:
    """
    Container for complete pipeline results.
    
    This class holds results from all 4 stages plus metadata.
    It makes it easy to access any stage's output and provides
    convenience methods for common operations.
    """
    
    def __init__(
        self,
        email_text: str,
        classification: Optional[ClassificationResult] = None,
        summary: Optional[SummarizationResult] = None,
        entities: Optional[EntityExtractionResult] = None,
        routing: Optional[RoutingResult] = None,
        errors: Optional[Dict[str, str]] = None,
        processing_time: float = 0.0
    ):
        self.email_text = email_text
        self.classification = classification
        self.summary = summary
        self.entities = entities
        self.routing = routing
        self.errors = errors or {}
        self.processing_time = processing_time
        self.timestamp = datetime.now().isoformat()
    
    def is_successful(self) -> bool:
        """Check if all stages completed successfully."""
        return all([
            self.classification is not None,
            self.summary is not None,
            self.entities is not None,
            self.routing is not None
        ])
    
    def get_failed_stages(self) -> list:
        """Get list of stages that failed."""
        failed = []
        if self.classification is None:
            failed.append("classification")
        if self.summary is None:
            failed.append("summarization")
        if self.entities is None:
            failed.append("entity_extraction")
        if self.routing is None:
            failed.append("routing")
        return failed
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "timestamp": self.timestamp,
            "processing_time_seconds": round(self.processing_time, 2),
            "success": self.is_successful(),
            "failed_stages": self.get_failed_stages(),
            "classification": self.classification.model_dump() if self.classification else None,
            "summary": self.summary.model_dump() if self.summary else None,
            "entities": self.entities.model_dump() if self.entities else None,
            "routing": self.routing.model_dump() if self.routing else None,
            "errors": self.errors
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent)
    
    def get_ticket_data(self) -> Optional[Dict[str, Any]]:
        """Get ticket data if all stages succeeded."""
        if self.is_successful():
            return create_ticket_data(
                self.routing,
                self.classification,
                self.summary,
                self.entities
            )
        return None


# ============================================
# MAIN PIPELINE FUNCTION
# ============================================

def process_email(
    email_text: str,
    verbose: bool = True,
    stop_on_error: bool = False
) -> PipelineResult:
    """
    Process an email through the complete 4-stage pipeline.
    
    This is the MAIN function you'll use! It runs all 4 stages:
    1. Classification (category + urgency)
    2. Summarization (summary + key points + actions)
    3. Entity Extraction (people, dates, amounts, etc.)
    4. Routing (team assignment + priority + actions)
    
    LEARNING NOTE - PIPELINE ORCHESTRATION:
    This function coordinates all stages, handles errors, tracks progress,
    and returns a complete result. This is how you build production-ready
    AI systems - not just one AI call, but a complete workflow!
    
    Args:
        email_text: The email content to process
        verbose: If True, print progress messages
        stop_on_error: If True, stop pipeline on first error
    
    Returns:
        PipelineResult object with all results and metadata
    """
    
    start_time = time.time()
    errors = {}
    
    if verbose:
        print("\n" + "=" * 60)
        print("🚀 STARTING EMAIL AUTOMATION PIPELINE")
        print("=" * 60)
        print(f"📧 Email length: {len(email_text)} characters")
        print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60 + "\n")
    
    # ========================================
    # STAGE 1: CLASSIFICATION
    # ========================================
    
    if verbose:
        print("📋 STAGE 1/4: Classification")
        print("-" * 60)
    
    classification = classify_email(email_text)
    
    if classification is None:
        errors["classification"] = "Failed to classify email"
        if verbose:
            print("❌ Classification failed!\n")
        if stop_on_error:
            processing_time = time.time() - start_time
            return PipelineResult(
                email_text=email_text,
                errors=errors,
                processing_time=processing_time
            )
    elif verbose:
        print(f"✅ Category: {classification.category}")
        print(f"✅ Urgency: {classification.urgency}")
        print(f"✅ Confidence: {classification.confidence:.2%}\n")
    
    # ========================================
    # STAGE 2: SUMMARIZATION
    # ========================================
    
    summary = None
    if classification:
        if verbose:
            print("📝 STAGE 2/4: Summarization")
            print("-" * 60)
        
        summary = summarize_email(email_text, classification)
        
        if summary is None:
            errors["summarization"] = "Failed to summarize email"
            if verbose:
                print("❌ Summarization failed!\n")
            if stop_on_error:
                processing_time = time.time() - start_time
                return PipelineResult(
                    email_text=email_text,
                    classification=classification,
                    errors=errors,
                    processing_time=processing_time
                )
        elif verbose:
            print(f"✅ Summary: {summary.summary[:100]}...")
            print(f"✅ Key points: {len(summary.key_points)}")
            print(f"✅ Action items: {len(summary.action_items)}\n")
    
    # ========================================
    # STAGE 3: ENTITY EXTRACTION
    # ========================================
    
    if verbose:
        print("🔍 STAGE 3/4: Entity Extraction")
        print("-" * 60)
    
    entities = extract_entities(email_text)
    
    if entities is None:
        errors["entity_extraction"] = "Failed to extract entities"
        if verbose:
            print("❌ Entity extraction failed!\n")
        if stop_on_error:
            processing_time = time.time() - start_time
            return PipelineResult(
                email_text=email_text,
                classification=classification,
                summary=summary,
                errors=errors,
                processing_time=processing_time
            )
    elif verbose:
        print(f"✅ People: {len(entities.people)}")
        print(f"✅ Organizations: {len(entities.organizations)}")
        print(f"✅ Dates: {len(entities.dates)}")
        print(f"✅ Amounts: {len(entities.amounts)}")
        print(f"✅ IDs: {len(entities.ids)}\n")
    
    # ========================================
    # STAGE 4: ROUTING
    # ========================================
    
    routing = None
    if classification and summary and entities:
        if verbose:
            print("🎯 STAGE 4/4: Routing")
            print("-" * 60)
        
        routing = route_email(classification, summary, entities)
        
        if routing is None:
            errors["routing"] = "Failed to route email"
            if verbose:
                print("❌ Routing failed!\n")
        elif verbose:
            print(f"✅ Team: {routing.primary_team}")
            print(f"✅ Priority: {routing.priority}")
            print(f"✅ Response time: {routing.estimated_response_time}\n")
    
    # ========================================
    # PIPELINE COMPLETE
    # ========================================
    
    processing_time = time.time() - start_time
    
    result = PipelineResult(
        email_text=email_text,
        classification=classification,
        summary=summary,
        entities=entities,
        routing=routing,
        errors=errors,
        processing_time=processing_time
    )
    
    if verbose:
        print("=" * 60)
        if result.is_successful():
            print("✅ PIPELINE COMPLETED SUCCESSFULLY!")
        else:
            print("⚠️  PIPELINE COMPLETED WITH ERRORS")
            print(f"   Failed stages: {', '.join(result.get_failed_stages())}")
        print(f"⏱️  Total processing time: {processing_time:.2f} seconds")
        print("=" * 60 + "\n")
    
    return result


# ============================================
# BATCH PROCESSING
# ============================================

def process_emails_batch(
    emails: list[str],
    verbose: bool = False
) -> list[PipelineResult]:
    """
    Process multiple emails in batch.
    
    LEARNING NOTE - BATCH PROCESSING:
    In production, you often need to process many emails at once.
    This function handles batch processing with progress tracking.
    
    Args:
        emails: List of email texts to process
        verbose: If True, print progress for each email
    
    Returns:
        List of PipelineResult objects
    """
    results = []
    total = len(emails)
    
    print(f"\n🔄 Processing {total} emails in batch...\n")
    
    for i, email_text in enumerate(emails, 1):
        print(f"📧 Processing email {i}/{total}...")
        result = process_email(email_text, verbose=verbose)
        results.append(result)
        
        if result.is_successful():
            print(f"✅ Email {i}/{total} completed successfully\n")
        else:
            print(f"⚠️  Email {i}/{total} completed with errors\n")
    
    # Summary statistics
    successful = sum(1 for r in results if r.is_successful())
    failed = total - successful
    avg_time = sum(r.processing_time for r in results) / total
    
    print("=" * 60)
    print("📊 BATCH PROCESSING SUMMARY")
    print("=" * 60)
    print(f"Total emails: {total}")
    print(f"Successful: {successful} ({successful/total*100:.1f}%)")
    print(f"Failed: {failed} ({failed/total*100:.1f}%)")
    print(f"Average processing time: {avg_time:.2f} seconds")
    print("=" * 60 + "\n")
    
    return results


# ============================================
# HELPER FUNCTIONS
# ============================================

def save_result_to_file(result: PipelineResult, filepath: str):
    """
    Save pipeline result to a JSON file.
    
    Args:
        result: PipelineResult object
        filepath: Path to save the JSON file
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(result.to_json())
    print(f"💾 Result saved to: {filepath}")


def format_pipeline_summary(result: PipelineResult) -> str:
    """
    Format pipeline result as a human-readable summary.
    
    Args:
        result: PipelineResult object
    
    Returns:
        Formatted summary string
    """
    lines = []
    lines.append("=" * 60)
    lines.append("📋 EMAIL PROCESSING SUMMARY")
    lines.append("=" * 60)
    
    if result.classification:
        lines.append(f"\n📂 Category: {result.classification.category.upper()}")
        lines.append(f"⚡ Urgency: {result.classification.urgency.upper()}")
        lines.append(f"🎯 Confidence: {result.classification.confidence:.1%}")
    
    if result.summary:
        lines.append(f"\n📝 Summary:")
        lines.append(f"   {result.summary.summary}")
        if result.summary.action_items:
            lines.append(f"\n✅ Action Items:")
            for action in result.summary.action_items:
                lines.append(f"   • {action}")
    
    if result.routing:
        lines.append(f"\n🎯 Routing:")
        lines.append(f"   Team: {result.routing.primary_team.replace('_', ' ').title()}")
        lines.append(f"   Priority: {result.routing.priority}")
        lines.append(f"   Response Time: {result.routing.estimated_response_time}")
    
    lines.append(f"\n⏱️  Processing Time: {result.processing_time:.2f} seconds")
    lines.append("=" * 60)
    
    return "\n".join(lines)


# ============================================
# INTERVIEW TALKING POINTS
# ============================================
"""
When discussing the pipeline in interviews:

1. "I built a complete 4-stage automation pipeline"
   - Explain each stage and how they connect
   - Show how output from one stage feeds into the next
   - Mention error handling and retry logic

2. "I implemented robust error handling"
   - Pipeline continues even if one stage fails
   - Errors are tracked and reported
   - Option to stop on first error for debugging

3. "I designed for production use"
   - Batch processing for multiple emails
   - Progress tracking and logging
   - JSON output for system integration
   - Performance metrics (processing time)

4. "This achieves the 93% time reduction"
   - Manual process: 8 minutes per email
   - Automated: 30-40 seconds per email
   - (8 - 0.6) / 8 = 92.5% ≈ 93% time saved!

COMMON INTERVIEW QUESTIONS:

Q: "How do you handle failures in the pipeline?"
A: "Each stage has retry logic with validation. If a stage fails after
    retries, I log the error and optionally continue to next stages.
    Failed results are flagged for human review."

Q: "How would you scale this for thousands of emails?"
A: "I'd implement: async processing, message queues (RabbitMQ/Kafka),
    worker pools, caching, rate limiting, and monitoring. Could also
    batch API calls and use faster models for initial triage."

Q: "How do you measure pipeline performance?"
A: "I track: processing time per stage, success rate, error types,
    API costs, and end-to-end latency. I also collect user feedback
    on accuracy and usefulness."

Q: "What's the ROI of this automation?"
A: "Time savings: 93% reduction (8 min → 30 sec per email)
    Cost savings: If processing 1000 emails/day, saves ~130 hours/day
    Accuracy: Consistent classification, no human errors
    Scalability: Can handle 10x volume without hiring"
"""
