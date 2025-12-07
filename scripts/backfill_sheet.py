import json
import os
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build
from google.cloud import pubsub_v1

# --- Configuration ---
SPREADSHEET_ID = "1-CPcEPbrr1-jA1-ea-ubt2LS3yi6_VxhYpgjpZxRAzc" 
RANGE_NAME = "Sheet1!A3:F" # Skip header row (row 1) and column headers (row 2), start from row 3

PROJECT_ID = "ci-cd-479900"
TOPIC_ID = "job-applications-topic"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SERVICE_ACCOUNT_FILE = os.path.join(SCRIPT_DIR, "sheets-sa-key.json")

# --- Setup ---
SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']
creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=SCOPES)
service = build('sheets', 'v4', credentials=creds)
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)

def backfill_all_data():
    """Reads ALL rows from the Google Sheet and publishes them to Pub/Sub."""
    print("Starting backfill of all existing data...")
    print(f"Sheet ID: {SPREADSHEET_ID}")
    print(f"Range: {RANGE_NAME}")
    
    try:
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=SPREADSHEET_ID,
                                    range=RANGE_NAME).execute()
        values = result.get('values', [])
        
        print(f"Found {len(values)} rows to backfill")
        
        published_count = 0
        for i, row in enumerate(values):
            try:
                # Handle potentially missing columns by padding
                # Expected: Date, Company, Role, Status, Location, Source
                padded_row = row + [""] * (6 - len(row))
                
                # Actual sheet structure (from headers):
                # A: DATE, B: ROLE NAME, C: COMPANY NAME, D: SOURCE, E: STATUS, F: JOB POST URL
                # Row 2 headers: A=DATE, B=ROLE NAME, C=COMPANY NAME, D=SOURCE, E=STATUS, F=JOB POST URL
                # Row 3+ data: A=date, B=role, C=company, D=source_platform, E=status, F=url
                message = {
                    "date_applied": padded_row[0].strip() if len(padded_row) > 0 and padded_row[0] else "",
                    "role": padded_row[1].strip() if len(padded_row) > 1 and padded_row[1] else "",  # B: ROLE NAME
                    "company": padded_row[2].strip() if len(padded_row) > 2 and padded_row[2] else "",  # C: COMPANY NAME (REQUIRED)
                    "source": padded_row[3].strip() if len(padded_row) > 3 and padded_row[3] else "",  # D: SOURCE (LinkedIn, Careers, etc)
                    "status": padded_row[4].strip() if len(padded_row) > 4 and padded_row[4] else "",  # E: STATUS
                    "location": "",  # Not in sheet, leave empty
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                # Skip rows without company (required field)
                if not message["company"]:
                    continue
                
                # Publish to Pub/Sub
                data_str = json.dumps(message)
                publisher.publish(topic_path, data_str.encode("utf-8"))
                published_count += 1
                
                if published_count % 50 == 0:
                    print(f"Published {published_count}/{len(values)} rows...")
                    
            except Exception as e:
                print(f"Error processing row {i+1}: {e}")
                continue
        
        print(f"\n✅ Backfill complete! Published {published_count} rows to Pub/Sub.")
        print("Data will appear in BigQuery within 1-2 minutes.")
        
    except Exception as e:
        print(f"❌ Error during backfill: {e}")
        raise

if __name__ == "__main__":
    backfill_all_data()

