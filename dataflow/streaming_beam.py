import argparse
import json
import logging
from datetime import datetime
import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions, GoogleCloudOptions, StandardOptions

class ParseMessage(beam.DoFn):
    """Parses the raw Pub/Sub message into a dictionary."""
    def process(self, element):
        try:
            # The element from Pub/Sub is a bytestring
            record = json.loads(element.decode('utf-8'))
            yield record
        except Exception as e:
            logging.error(f"Error parsing message: {e}")

class TransformForBigQuery(beam.DoFn):
    """Transforms the record to match BigQuery schema requirements."""
    def process(self, element):
        try:
            # Ensure company is not empty (REQUIRED field)
            company = element.get('company', '').strip()
            if not company:
                company = 'Unknown'
            element['company'] = company
            
            # Convert date_applied string to DATE format (YYYY-MM-DD) or None
            date_str = str(element.get('date_applied', '')).strip()
            if date_str and date_str.lower() not in ['', 'none', 'null', 'n/a']:
                try:
                    # Try parsing common date formats (including "Dec 5 2025" format from sheet)
                    for fmt in ['%b %d %Y', '%B %d %Y', '%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y/%m/%d', '%d-%m-%Y', '%Y-%m-%d %H:%M:%S']:
                        try:
                            dt = datetime.strptime(date_str, fmt)
                            element['date_applied'] = dt.strftime('%Y-%m-%d')
                            break
                        except ValueError:
                            continue
                    else:
                        # If no format matches, set to None
                        element['date_applied'] = None
                except Exception as e:
                    logging.warning(f"Could not parse date '{date_str}': {e}")
                    element['date_applied'] = None
            else:
                element['date_applied'] = None
            
            # Ensure timestamp is in correct format (BigQuery TIMESTAMP format: YYYY-MM-DD HH:MM:SS)
            timestamp_str = element.get('timestamp', '')
            if timestamp_str:
                try:
                    # Try to parse ISO format
                    if 'T' in timestamp_str or 'Z' in timestamp_str:
                        ts_clean = timestamp_str.replace('Z', '').replace('+00:00', '').replace('T', ' ')
                        dt = datetime.fromisoformat(ts_clean.split('.')[0])  # Remove microseconds if present
                        element['timestamp'] = dt.strftime('%Y-%m-%d %H:%M:%S')
                    else:
                        # Already in the right format
                        element['timestamp'] = timestamp_str
                except Exception as e:
                    logging.warning(f"Could not parse timestamp '{timestamp_str}': {e}")
                    element['timestamp'] = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
            else:
                element['timestamp'] = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
            
            # Ensure other fields are strings (not None)
            element['role'] = str(element.get('role', '') or '').strip()
            element['status'] = str(element.get('status', '') or '').strip()
            element['location'] = str(element.get('location', '') or '').strip()
            element['source'] = str(element.get('source', '') or '').strip()
            
            yield element
        except Exception as e:
            logging.error(f"Error transforming record: {e}, record: {element}")
            # Don't yield on error - skip this record

def run(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '--input_subscription',
        help='Input PubSub subscription of the form "projects/<PROJECT>/subscriptions/<SUBSCRIPTION>".',
        required=True)
    parser.add_argument(
        '--output_table',
        help='Output BigQuery table for results specified as: PROJECT:DATASET.TABLE',
        required=True)
    
    known_args, pipeline_args = parser.parse_known_args(argv)

    pipeline_options = PipelineOptions(pipeline_args)
    pipeline_options.view_as(StandardOptions).streaming = True

    # Define the BigQuery schema to match our Terraform definition
    table_schema = {
        'fields': [
            {'name': 'date_applied', 'type': 'DATE', 'mode': 'NULLABLE'},
            {'name': 'company', 'type': 'STRING', 'mode': 'REQUIRED'},
            {'name': 'role', 'type': 'STRING', 'mode': 'NULLABLE'},
            {'name': 'status', 'type': 'STRING', 'mode': 'NULLABLE'},
            {'name': 'location', 'type': 'STRING', 'mode': 'NULLABLE'},
            {'name': 'source', 'type': 'STRING', 'mode': 'NULLABLE'},
            {'name': 'timestamp', 'type': 'TIMESTAMP', 'mode': 'REQUIRED'}
        ]
    }

    with beam.Pipeline(options=pipeline_options) as p:
        (
            p
            | "ReadFromPubSub" >> beam.io.ReadFromPubSub(subscription=known_args.input_subscription)
            | "ParseJSON" >> beam.ParDo(ParseMessage())
            | "TransformForBigQuery" >> beam.ParDo(TransformForBigQuery())
            | "WriteToBigQuery" >> beam.io.WriteToBigQuery(
                known_args.output_table,
                schema=table_schema,
                write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
                create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED
            )
        )

if __name__ == '__main__':
    logging.getLogger().setLevel(logging.INFO)
    run()

