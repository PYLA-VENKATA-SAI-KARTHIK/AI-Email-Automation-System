"""
============================================
GMAIL API INTEGRATION MODULE
============================================

This module fetches emails from Gmail in real-time using the Gmail API.

PURPOSE:
- Connect to Gmail account securely
- Fetch unread emails automatically
- Extract email content and metadata
- Mark emails as processed

WHY THIS MATTERS:
- Enables real-time email processing
- No manual copy-paste needed
- Fully automated workflow
- Production-ready integration

LEARNING NOTES:
This demonstrates:
1. OAuth2 authentication with Google
2. Gmail API usage
3. Email parsing and extraction
4. Secure credential management
"""

import os
import base64
import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional
from email.mime.text import MIMEText

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


# Gmail API scopes - what permissions we need
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',  # Read emails
    'https://www.googleapis.com/auth/gmail.modify',    # Mark as read
]


class GmailFetcher:
    """
    Gmail API client for fetching and processing emails.
    
    This class handles:
    - Authentication with Gmail
    - Fetching unread emails
    - Extracting email content
    - Marking emails as processed
    """
    
    def __init__(self, credentials_file: str = 'credentials.json'):
        """
        Initialize Gmail fetcher.
        
        Args:
            credentials_file: Path to OAuth2 credentials JSON file
        """
        self.credentials_file = credentials_file
        self.token_file = 'token.pickle'
        self.service = None
        
    def authenticate(self) -> bool:
        """
        Authenticate with Gmail API using OAuth2.
        
        LEARNING NOTE - OAUTH2 FLOW:
        1. Check if we have saved credentials (token.pickle)
        2. If yes and valid, use them
        3. If expired, refresh them
        4. If no credentials, start OAuth2 flow (opens browser)
        5. Save credentials for next time
        
        Returns:
            True if authentication successful, False otherwise
        """
        creds = None
        
        # Check if we have saved credentials
        if os.path.exists(self.token_file):
            print("📂 Loading saved credentials...")
            with open(self.token_file, 'rb') as token:
                creds = pickle.load(token)
        
        # If no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("🔄 Refreshing expired credentials...")
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print(f"❌ Failed to refresh credentials: {e}")
                    creds = None
            
            if not creds:
                if not os.path.exists(self.credentials_file):
                    print(f"❌ Credentials file not found: {self.credentials_file}")
                    print("📝 Please download credentials.json from Google Cloud Console")
                    return False
                
                print("🔐 Starting OAuth2 authentication...")
                print("📱 Your browser will open for authentication")
                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                    print("✅ Authentication successful!")
                except Exception as e:
                    print(f"❌ Authentication failed: {e}")
                    return False
            
            # Save credentials for next time
            print("💾 Saving credentials...")
            with open(self.token_file, 'wb') as token:
                pickle.dump(creds, token)
        
        # Build Gmail service
        try:
            self.service = build('gmail', 'v1', credentials=creds)
            print("✅ Gmail API connected successfully!")
            return True
        except Exception as e:
            print(f"❌ Failed to build Gmail service: {e}")
            return False
    
    def fetch_unread_emails(self, max_results: int = 10) -> List[Dict[str, Any]]:
        """
        Fetch unread emails from Gmail.
        
        Args:
            max_results: Maximum number of emails to fetch
        
        Returns:
            List of email dictionaries with content and metadata
        """
        if not self.service:
            print("❌ Not authenticated. Call authenticate() first.")
            return []
        
        try:
            print(f"📧 Fetching up to {max_results} unread emails...")
            
            # Query for unread emails
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',  # Only unread emails
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            
            if not messages:
                print("📭 No unread emails found.")
                return []
            
            print(f"📬 Found {len(messages)} unread email(s)")
            
            # Fetch full content for each email
            emails = []
            for i, message in enumerate(messages, 1):
                print(f"📄 Fetching email {i}/{len(messages)}...")
                email_data = self._get_email_content(message['id'])
                if email_data:
                    emails.append(email_data)
            
            print(f"✅ Successfully fetched {len(emails)} email(s)")
            return emails
            
        except HttpError as error:
            print(f"❌ Gmail API error: {error}")
            return []
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return []
    
    def _get_email_content(self, message_id: str) -> Optional[Dict[str, Any]]:
        """
        Get full content of a specific email.
        
        Args:
            message_id: Gmail message ID
        
        Returns:
            Dictionary with email content and metadata
        """
        try:
            # Get full message
            message = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()
            
            # Extract headers
            headers = message['payload']['headers']
            subject = self._get_header(headers, 'Subject')
            sender = self._get_header(headers, 'From')
            date = self._get_header(headers, 'Date')
            
            # Extract body
            body = self._extract_body(message['payload'])
            
            # Combine into email text
            email_text = f"Subject: {subject}\nFrom: {sender}\nDate: {date}\n\n{body}"
            
            return {
                'id': message_id,
                'subject': subject,
                'sender': sender,
                'date': date,
                'body': body,
                'full_text': email_text,
                'thread_id': message.get('threadId'),
                'labels': message.get('labelIds', [])
            }
            
        except Exception as e:
            print(f"⚠️  Failed to fetch email {message_id}: {e}")
            return None
    
    def _get_header(self, headers: List[Dict], name: str) -> str:
        """Extract specific header value from email headers."""
        for header in headers:
            if header['name'].lower() == name.lower():
                return header['value']
        return ''
    
    def _extract_body(self, payload: Dict) -> str:
        """
        Extract email body from payload.
        
        Handles both plain text and multipart emails.
        """
        body = ''
        
        if 'body' in payload and 'data' in payload['body']:
            # Simple email with body
            body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')
        elif 'parts' in payload:
            # Multipart email
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        body += base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                elif 'parts' in part:
                    # Nested parts
                    body += self._extract_body(part)
        
        return body.strip()
    
    def mark_as_read(self, message_id: str) -> bool:
        """
        Mark an email as read.
        
        Args:
            message_id: Gmail message ID
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            return True
        except Exception as e:
            print(f"⚠️  Failed to mark email as read: {e}")
            return False
    
    def add_label(self, message_id: str, label_name: str) -> bool:
        """
        Add a label to an email.
        
        Args:
            message_id: Gmail message ID
            label_name: Label to add (e.g., 'PROCESSED', 'URGENT')
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Get or create label
            label_id = self._get_or_create_label(label_name)
            if not label_id:
                return False
            
            # Add label to message
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'addLabelIds': [label_id]}
            ).execute()
            return True
        except Exception as e:
            print(f"⚠️  Failed to add label: {e}")
            return False
    
    def _get_or_create_label(self, label_name: str) -> Optional[str]:
        """Get label ID or create if doesn't exist."""
        try:
            # List existing labels
            results = self.service.users().labels().list(userId='me').execute()
            labels = results.get('labels', [])
            
            # Check if label exists
            for label in labels:
                if label['name'] == label_name:
                    return label['id']
            
            # Create new label
            label_object = {
                'name': label_name,
                'labelListVisibility': 'labelShow',
                'messageListVisibility': 'show'
            }
            created_label = self.service.users().labels().create(
                userId='me',
                body=label_object
            ).execute()
            
            return created_label['id']
            
        except Exception as e:
            print(f"⚠️  Failed to get/create label: {e}")
            return None


# ============================================
# HELPER FUNCTIONS
# ============================================

def fetch_and_process_emails(max_emails: int = 10) -> List[Dict[str, Any]]:
    """
    Convenience function to fetch emails.
    
    Args:
        max_emails: Maximum number of emails to fetch
    
    Returns:
        List of email dictionaries
    """
    fetcher = GmailFetcher()
    
    if not fetcher.authenticate():
        print("❌ Authentication failed")
        return []
    
    emails = fetcher.fetch_unread_emails(max_results=max_emails)
    return emails


# ============================================
# TESTING FUNCTION
# ============================================

def test_gmail_fetcher():
    """Test Gmail fetcher functionality."""
    print("🧪 Testing Gmail Fetcher...\n")
    
    fetcher = GmailFetcher()
    
    # Test authentication
    print("=" * 60)
    print("TEST 1: Authentication")
    print("=" * 60)
    if not fetcher.authenticate():
        print("❌ Authentication test failed")
        return
    print("✅ Authentication test passed\n")
    
    # Test fetching emails
    print("=" * 60)
    print("TEST 2: Fetch Unread Emails")
    print("=" * 60)
    emails = fetcher.fetch_unread_emails(max_results=5)
    
    if emails:
        print(f"\n✅ Fetched {len(emails)} email(s)")
        print("\nFirst email preview:")
        print(f"  Subject: {emails[0]['subject']}")
        print(f"  From: {emails[0]['sender']}")
        print(f"  Body preview: {emails[0]['body'][:100]}...")
    else:
        print("📭 No unread emails found (this is okay!)")
    
    print("\n✨ Gmail fetcher tests complete!")


if __name__ == "__main__":
    # Run tests when this file is executed directly
    test_gmail_fetcher()


# ============================================
# INTERVIEW TALKING POINTS:
# ============================================
"""
When discussing Gmail integration in interviews:

1. "I integrated Gmail API for real-time email processing"
   - Explain OAuth2 authentication flow
   - Show how emails are fetched automatically
   - Mention secure credential management

2. "I implemented proper authentication and security"
   - OAuth2 with token refresh
   - Credentials stored securely
   - Minimal required permissions (scopes)

3. "I handled email parsing for different formats"
   - Plain text and multipart emails
   - Header extraction
   - Body decoding from base64

4. "I added email management features"
   - Mark as read after processing
   - Add labels for organization
   - Thread tracking

COMMON INTERVIEW QUESTIONS:

Q: "How do you authenticate with Gmail?"
A: "I use OAuth2 authentication with Google's official library. The first time,
    it opens a browser for user consent. Then I save the credentials securely
    in token.pickle for future use, with automatic token refresh."

Q: "How do you handle different email formats?"
A: "I parse both simple and multipart MIME emails. I extract headers for
    metadata and decode the body from base64. I handle nested parts
    recursively to get all text content."

Q: "What about security and privacy?"
A: "I use minimal required scopes (read and modify only), store credentials
    securely, never log sensitive data, and follow Google's security best
    practices. In production, I'd use service accounts for server-to-server."

Q: "How would you scale this?"
A: "For production, I'd use: pub/sub for real-time notifications, service
    accounts for automation, batch processing for efficiency, and proper
    error handling with retries and logging."
"""
