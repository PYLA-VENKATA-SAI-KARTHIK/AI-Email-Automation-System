"""
============================================
MAIN ENTRY POINT - EMAIL AUTOMATION SYSTEM
============================================

This is the main file to run the email automation system.

USAGE:
    python main.py                    # Process sample emails
    python main.py --file email.txt   # Process specific email file
    python main.py --batch            # Process all sample emails

LEARNING NOTE:
This file demonstrates how to use the complete pipeline in practice.
Study this to understand how all the pieces fit together!
"""

import os
import sys
import argparse
from pathlib import Path

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.pipeline import process_email, process_emails_batch, format_pipeline_summary, save_result_to_file


# ============================================
# SAMPLE EMAIL FOR QUICK TESTING
# ============================================

SAMPLE_EMAIL = """
Subject: URGENT: Production Database Connection Issues

Hi Tech Support,

We're experiencing critical issues with our production database. Multiple customers 
are reporting they cannot access their accounts, and we're seeing connection timeout 
errors in our logs.

Error details:
- Error Code: DB_CONNECTION_TIMEOUT
- Affected Service: user-authentication-service
- Started: Today at 14:30 UTC
- Impact: ~500 users unable to login

This is affecting our SLA and we need immediate assistance. Our customer success 
team is getting overwhelmed with support tickets.

Can someone from the database team look into this ASAP? We need this resolved 
within the next hour to avoid major customer churn.

Technical details:
- Database: PostgreSQL 14.2
- Connection Pool: HikariCP
- Max Connections: 100 (currently at 98)
- Server: prod-db-01.company.com

Please escalate to senior engineers if needed.

Thanks,
Alex Rodriguez
DevOps Lead
alex.rodriguez@company.com
+1-555-0198
Ticket ID: TECH-9876
"""


# ============================================
# HELPER FUNCTIONS
# ============================================

def load_email_from_file(filepath: str) -> str:
    """Load email content from a text file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"❌ Error: File not found: {filepath}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        sys.exit(1)


def load_sample_emails() -> list[tuple[str, str]]:
    """Load all sample emails from sample_data directory."""
    sample_dir = Path("sample_data")
    if not sample_dir.exists():
        print(f"⚠️  Warning: sample_data directory not found")
        return []
    
    emails = []
    for filepath in sample_dir.glob("*.txt"):
        try:
            content = filepath.read_text(encoding='utf-8')
            emails.append((filepath.name, content))
        except Exception as e:
            print(f"⚠️  Warning: Could not read {filepath.name}: {e}")
    
    return emails


def display_welcome():
    """Display welcome message."""
    print("\n" + "=" * 70)
    print("🤖 AI-POWERED EMAIL & DOCUMENT AUTOMATION SYSTEM")
    print("=" * 70)
    print("This system demonstrates:")
    print("  • Multi-stage LLM workflow (Classification → Summarization → Extraction → Routing)")
    print("  • Prompt engineering and chaining")
    print("  • JSON schema validation")
    print("  • Automated decision pipelines")
    print("=" * 70 + "\n")


def display_results(result, save_json: bool = False):
    """Display pipeline results in a formatted way."""
    # Show formatted summary
    print(format_pipeline_summary(result))
    
    # Show ticket data if successful
    if result.is_successful():
        ticket_data = result.get_ticket_data()
        if ticket_data:
            print("\n📋 TICKET DATA (Ready for integration):")
            print("-" * 60)
            print(f"Subject: {ticket_data['subject']}")
            print(f"Assigned to: {ticket_data['assigned_team'].replace('_', ' ').title()}")
            print(f"Priority: {ticket_data['priority']}")
            print(f"Customer: {ticket_data.get('customer_name', 'Unknown')}")
            if ticket_data.get('customer_email'):
                print(f"Email: {ticket_data['customer_email']}")
            print("-" * 60)
    
    # Save to file if requested
    if save_json:
        timestamp = result.timestamp.replace(':', '-').replace('.', '-')
        filename = f"result_{timestamp}.json"
        save_result_to_file(result, filename)


# ============================================
# MAIN FUNCTION
# ============================================

def main():
    """Main entry point for the application."""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="AI-Powered Email Automation System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                           # Process built-in sample email
  python main.py --file email.txt          # Process specific email file
  python main.py --batch                   # Process all sample emails
  python main.py --file email.txt --save   # Save results to JSON file
        """
    )
    
    parser.add_argument(
        '--file', '-f',
        type=str,
        help='Path to email text file to process'
    )
    
    parser.add_argument(
        '--batch', '-b',
        action='store_true',
        help='Process all sample emails in batch'
    )
    
    parser.add_argument(
        '--save', '-s',
        action='store_true',
        help='Save results to JSON file'
    )
    
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Minimal output (no stage-by-stage progress)'
    )
    
    args = parser.parse_args()
    
    # Display welcome message
    if not args.quiet:
        display_welcome()
    
    # Check if .env file exists
    if not Path('.env').exists():
        print("⚠️  WARNING: .env file not found!")
        print("Please create a .env file with your GEMINI_API_KEY")
        print("See .env.example for template\n")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            print("Exiting...")
            sys.exit(0)
        print()
    
    # ========================================
    # BATCH PROCESSING MODE
    # ========================================
    
    if args.batch:
        print("📦 BATCH PROCESSING MODE\n")
        emails = load_sample_emails()
        
        if not emails:
            print("❌ No sample emails found in sample_data directory")
            sys.exit(1)
        
        print(f"Found {len(emails)} sample emails\n")
        
        # Process all emails
        email_texts = [content for _, content in emails]
        results = process_emails_batch(email_texts, verbose=not args.quiet)
        
        # Save results if requested
        if args.save:
            for i, result in enumerate(results):
                filename = f"batch_result_{i+1}.json"
                save_result_to_file(result, filename)
        
        return
    
    # ========================================
    # SINGLE EMAIL PROCESSING MODE
    # ========================================
    
    # Determine which email to process
    if args.file:
        print(f"📧 Processing email from file: {args.file}\n")
        email_text = load_email_from_file(args.file)
    else:
        print("📧 Processing built-in sample email\n")
        email_text = SAMPLE_EMAIL
    
    # Process the email
    result = process_email(email_text, verbose=not args.quiet)
    
    # Display results
    if not args.quiet:
        display_results(result, save_json=args.save)
    else:
        # Minimal output
        if result.is_successful():
            print(f"✅ Success! Processed in {result.processing_time:.2f}s")
            if result.routing:
                print(f"   → {result.routing.primary_team} (Priority {result.routing.priority})")
        else:
            print(f"❌ Failed: {', '.join(result.get_failed_stages())}")
    
    # Exit with appropriate code
    sys.exit(0 if result.is_successful() else 1)


# ============================================
# INTERACTIVE DEMO MODE
# ============================================

def demo_mode():
    """
    Interactive demo mode for learning and testing.
    Run this to see the system in action with explanations.
    """
    display_welcome()
    
    print("🎓 INTERACTIVE DEMO MODE")
    print("This will walk you through the entire pipeline step by step.\n")
    
    input("Press Enter to start...")
    
    # Load sample email
    print("\n📧 Loading sample email...")
    email_text = SAMPLE_EMAIL
    print(f"Email length: {len(email_text)} characters")
    print(f"Preview: {email_text[:200]}...\n")
    
    input("Press Enter to start processing...")
    
    # Process with verbose output
    result = process_email(email_text, verbose=True)
    
    # Show results
    print("\n" + "=" * 70)
    print("📊 FINAL RESULTS")
    print("=" * 70)
    
    display_results(result)
    
    # Explain the results
    print("\n💡 WHAT JUST HAPPENED?")
    print("-" * 70)
    print("1. Classification: AI determined the email category and urgency")
    print("2. Summarization: AI extracted key points and action items")
    print("3. Entity Extraction: AI found names, dates, IDs, and other data")
    print("4. Routing: AI decided which team should handle this and how")
    print("\nAll of this happened automatically in ~30-40 seconds!")
    print("Manual processing would take 8+ minutes per email.")
    print(f"Time saved: {((8*60 - result.processing_time) / (8*60) * 100):.1f}%")
    print("-" * 70 + "\n")


# ============================================
# ENTRY POINT
# ============================================

if __name__ == "__main__":
    # Check if running in demo mode
    if len(sys.argv) > 1 and sys.argv[1] == 'demo':
        demo_mode()
    else:
        main()


# ============================================
# INTERVIEW TALKING POINTS
# ============================================
"""
When discussing this file in interviews:

1. "I built a complete CLI application for the automation system"
   - Command-line interface with multiple modes
   - Batch processing capability
   - JSON output for integration
   - Error handling and user feedback

2. "I designed for ease of use"
   - Simple default behavior (just run python main.py)
   - Flexible options for different use cases
   - Clear progress messages and results
   - Demo mode for learning and testing

3. "I made it production-ready"
   - Proper argument parsing
   - File I/O with error handling
   - Exit codes for automation
   - JSON output for system integration

4. "This demonstrates the complete system"
   - Shows how all modules work together
   - Provides examples of real-world usage
   - Makes it easy to test and validate
   - Ready to integrate into larger systems

USAGE EXAMPLES FOR INTERVIEWS:

# Basic usage
python main.py

# Process specific email
python main.py --file customer_email.txt

# Batch processing
python main.py --batch

# Save results for integration
python main.py --file email.txt --save

# Quiet mode for automation
python main.py --file email.txt --quiet

# Interactive demo
python main.py demo
"""
