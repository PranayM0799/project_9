import time
import json
import os
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build
from google.cloud import pubsub_v1

# --- Configuration ---
# REPLACE THIS WITH YOUR ACTUAL SHEET ID
SPREADSHEET_ID = "1-CPcEPbrr1-jA1-ea-ubt2LS3yi6_VxhYpgjpZxRAzc" 
RANGE_NAME = "Sheet1!A3:F" # Skip header row (row 1) and column headers (row 2), start from row 3

PROJECT_ID = "ci-cd-479900"
TOPIC_ID = "job-applications-topic"
# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SERVICE_ACCOUNT_FILE = os.path.join(SCRIPT_DIR, "sheets-sa-key.json")

# --- Setup ---
SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']
creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=SCOPES)
service = build('sheets', 'v4', credentials=creds)
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)

# Keep track of rows we've already sent to avoid duplicates
processed_rows = set()

def get_sheet_data():
    """Reads data from the Google Sheet."""
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID,
                                range=RANGE_NAME).execute()
    values = result.get('values', [])
    return values

def publish_new_rows():
    print("Listening for new rows in Google Sheet...")
    print(f"Sheet ID: {SPREADSHEET_ID}")
    print(f"Range: {RANGE_NAME}")
    try:
        while True:
            rows = get_sheet_data()
            print(f"Found {len(rows)} rows in sheet")
            
            # Loop through all rows found
            for i, row in enumerate(rows):
                # Create a unique signature for the row (simple deduplication)
                # In production, you might use a dedicated ID column
                row_signature = "".join(row) 
                
                if row_signature not in processed_rows:
                    # Handle potentially missing columns by padding
                    # Actual sheet structure: A: DATE, B: ROLE NAME, C: COMPANY NAME, D: SOURCE, E: STATUS, F: JOB POST URL
                    padded_row = row + [""] * (6 - len(row))
                    
                    # Sheet structure confirmed:
                    # Row 2 headers: A=DATE, B=ROLE NAME, C=COMPANY NAME, D=SOURCE, E=STATUS, F=JOB POST URL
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
                    print(f"New Application Found: {message['company']} - {message['role']}")
                    
                    processed_rows.add(row_signature)
            
            time.sleep(10) # Check every 10 seconds

    except KeyboardInterrupt:
        print("Stopped.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    publish_new_rows()

