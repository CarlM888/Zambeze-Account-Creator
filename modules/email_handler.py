# modules/email_handler.py
import imaplib
import email
import re
from email.header import decode_header
import logging
from datetime import datetime, timedelta
from flask import current_app

logger = logging.getLogger(__name__)

class EmailHandler:
    def __init__(self, email_address, password, provider='gmail'):
        self.email = email_address
        self.password = password
        self.provider = provider
        self.imap_server = self._get_imap_server()
    
    def _get_imap_server(self):
        """Get IMAP server based on provider"""
        servers = {
            'gmail': 'imap.gmail.com',
            'outlook': 'imap-mail.outlook.com',
            'yahoo': 'imap.mail.yahoo.com'
        }
        return servers.get(self.provider, 'imap.gmail.com')
    
    def get_verification_link(self, timeout_minutes=5):
        """Retrieve verification link from email"""
        try:
            mail = imaplib.IMAP4_SSL(self.imap_server)
            mail.login(self.email, self.password)
            mail.select("INBOX")
            
            # Search for recent emails
            status, messages = mail.search(None, "ALL")
            email_ids = messages[0].split()
            
            if not email_ids:
                logger.warning("No emails found")
                return None
            
            # Get most recent email
            latest_email_id = email_ids[-1]
            status, msg_data = mail.fetch(latest_email_id, "(RFC822)")
            
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    
                    # Get email body
                    body = ""
                    if msg.is_multipart():
                        for part in msg.get_payload():
                            if part.get_content_type() == "text/plain":
                                body = part.get_payload(decode=True).decode()
                                break
                    else:
                        body = msg.get_payload(decode=True).decode()
                    
                    # Extract verification link
                    links = re.findall(r'https?://[^\s<>"{}|\\^`\[\]]*verify[^\s<>"{}|\\^`\[\]]*', body)
                    if links:
                        logger.info(f"Verification link found: {links[0]}")
                        mail.close()
                        return links[0]
            
            mail.close()
            logger.warning("No verification link found in email")
            return None
        
        except Exception as e:
            logger.error(f"Error retrieving email: {str(e)}")
            return None
    
    def wait_for_email(self, timeout_seconds=300, subject_filter=None):
        """Wait for email with optional subject filter"""
        start_time = datetime.utcnow()
        
        while (datetime.utcnow() - start_time).total_seconds() < timeout_seconds:
            try:
                mail = imaplib.IMAP4_SSL(self.imap_server)
                mail.login(self.email, self.password)
                mail.select("INBOX")
                
                status, messages = mail.search(None, "ALL")
                email_ids = messages[0].split()
                
                if email_ids:
                    latest_email_id = email_ids[-1]
                    status, msg_data = mail.fetch(latest_email_id, "(RFC822)")
                    
                    for response_part in msg_data:
                        if isinstance(response_part, tuple):
                            msg = email.message_from_bytes(response_part[1])
                            subject = msg.get("Subject")
                            
                            if subject_filter is None or subject_filter.lower() in subject.lower():
                                mail.close()
                                return True
                
                mail.close()
            except Exception as e:
                logger.error(f"Error checking email: {str(e)}")
            
            time.sleep(5)
        
        logger.warning(f"Email not received within {timeout_seconds} seconds")
        return False
