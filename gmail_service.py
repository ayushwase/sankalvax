import os
import base64
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from dotenv import load_dotenv

load_dotenv()

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
SENDER_EMAIL = os.getenv("GMAIL_SENDER")

def authenticate_gmail():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)

def get_po_email_and_pdf():
    try:
        service = authenticate_gmail()
        print("📡 Connected to Gmail API")

        results = service.users().messages().list(
            userId='me',
            q=f"from:{SENDER_EMAIL}",
            maxResults=1
        ).execute()

        messages = results.get('messages', [])
        print(f"📩 Found Messages: {messages}")

        if not messages:
            print("❌ No PO emails found.")
            return None, None

        msg = service.users().messages().get(userId='me', id=messages[0]['id']).execute()
        print("✅ Email fetched")

        body = ""
        pdf_data = None

        def extract_parts(parts):
            nonlocal body, pdf_data
            for part in parts:
                mime_type = part.get('mimeType')
                print(f"🔍 MIME type: {mime_type}")

                if mime_type in ['text/plain', 'text/html']:
                    data = part['body'].get('data')
                    if data and not body:
                        body = base64.urlsafe_b64decode(data).decode()
                        print("📝 Email body extracted")

                elif mime_type == 'application/pdf':
                    att_id = part['body'].get('attachmentId')
                    if att_id:
                        attachment = service.users().messages().attachments().get(
                            userId='me', messageId=msg['id'], id=att_id).execute()
                        pdf_data = base64.urlsafe_b64decode(attachment['data'])
                        print("📄 PDF extracted")

                elif part.get('parts'):
                    extract_parts(part['parts'])

        payload = msg['payload']
        if 'parts' in payload:
            extract_parts(payload['parts'])

        if not body:
            print("⚠️ Email body not found in any part.")
        if not pdf_data:
            print("⚠️ PDF attachment not found.")

        return body, pdf_data

    except HttpError as error:
        print(f"⚠️ Gmail API error: {error}")
        return None, None
