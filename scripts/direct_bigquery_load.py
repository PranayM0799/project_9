"""
Direct BigQuery Load Script
This script reads data from Google Sheets and writes directly to BigQuery,
bypassing Pub/Sub/Dataflow for the initial backfill.
"""
import os
import json
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build
from google.cloud import bigquery

# --- Configuration ---
SPREADSHEET_ID = "1-CPcEPbrr1-jA1-ea-ubt2LS3yi6_VxhYpgjpZxRAzc"
RANGE_NAME = "Sheet1!A3:F"  # Skip header rows, start from row 3

PROJECT_ID = "ci-cd-479900"
DATASET_ID = "job_analytics"
TABLE_ID = "raw_applications"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SERVICE_ACCOUNT_FILE = os.path.join(SCRIPT_DIR, "sheets-sa-key.json")

# --- Setup ---
SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']
creds = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE, scopes=SCOPES)
service = build('sheets', 'v4', credentials=creds)

# BigQuery client (uses default credentials)
bq_client = bigquery.Client(project=PROJECT_ID)
table_ref = bq_client.dataset(DATASET_ID).table(TABLE_ID)

def parse_date(date_str):
    """Parse various date formats to YYYY-MM-DD."""
    if not date_str or not date_str.strip():
        return None
    
    date_str = date_str.strip()
    formats = ['%b %d %Y', '%B %d %Y', '%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y/%m/%d', '%d-%m-%Y']
    
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt)
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    return None

def load_sheet_to_bigquery():
    """Reads all data from Google Sheet and writes directly to BigQuery."""
    print("Starting direct BigQuery load...")
    print(f"Sheet ID: {SPREADSHEET_ID}")
    print(f"Range: {RANGE_NAME}")
    
    try:
        # Read from Google Sheet
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=SPREADSHEET_ID,
                                    range=RANGE_NAME).execute()
        values = result.get('values', [])
        
        print(f"Found {len(values)} rows in sheet")
        
        # Prepare rows for BigQuery
        rows_to_insert = []
        skipped = 0
        
        for i, row in enumerate(values):
            try:
                # Handle potentially missing columns by padding
                padded_row = row + [""] * (6 - len(row))
                
                # Map columns: A=date, B=role, C=company, D=source, E=status, F=url
                company = padded_row[2].strip() if len(padded_row) > 2 and padded_row[2] else ""
                
                # Skip rows without company (required field)
                if not company:
                    skipped += 1
                    continue
                
                date_applied = parse_date(padded_row[0] if len(padded_row) > 0 else "")
                
                row_data = {
                    "date_applied": date_applied,
                    "company": company,
                    "role": padded_row[1].strip() if len(padded_row) > 1 and padded_row[1] else "",
                    "status": padded_row[4].strip() if len(padded_row) > 4 and padded_row[4] else "",
                    "location": "",
                    "source": padded_row[3].strip() if len(padded_row) > 3 and padded_row[3] else "",
                    "timestamp": datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
                }
                
                rows_to_insert.append(row_data)
                
                if len(rows_to_insert) % 100 == 0:
                    print(f"Prepared {len(rows_to_insert)} rows...")
                    
            except Exception as e:
                print(f"Error processing row {i+1}: {e}")
                skipped += 1
                continue
        
        print(f"\nPrepared {len(rows_to_insert)} rows for insertion (skipped {skipped} rows)")
        
        # Write to BigQuery in batches
        if rows_to_insert:
            print("Writing to BigQuery...")
            errors = bq_client.insert_rows_json(table_ref, rows_to_insert)
            
            if errors:
                print(f"❌ Errors occurred: {errors}")
            else:
                print(f"✅ Successfully inserted {len(rows_to_insert)} rows into BigQuery!")
        else:
            print("No rows to insert.")
            
    except Exception as e:
        print(f"❌ Error during load: {e}")
        raise

if __name__ == "__main__":
    load_sheet_to_bigquery()

