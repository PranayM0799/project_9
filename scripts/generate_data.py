import time
import json
import random
import uuid
from datetime import datetime
from google.cloud import pubsub_v1
from faker import Faker

# Configuration
PROJECT_ID = "ci-cd-479900"
TOPIC_ID = "social-media-events"

# Initialize
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)
fake = Faker()

PLATFORMS = ["tiktok", "instagram", "twitter", "facebook"]
EVENT_TYPES = ["post", "like", "comment", "share"]

def generate_event():
    """Generates a random social media event."""
    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": random.choice(EVENT_TYPES),
        "platform": random.choice(PLATFORMS),
        "user_id": fake.user_name(),
        "content": fake.sentence() if random.random() > 0.2 else None, # Some events might not have content
        "timestamp": datetime.utcnow().isoformat()
    }
    return event

def publish_messages(delay=1):
    print(f"Publishing messages to {topic_path}...")
    try:
        while True:
            data = generate_event()
            # Data must be a bytestring
            data_str = json.dumps(data)
            data_bytes = data_str.encode("utf-8")

            # Publish
            future = publisher.publish(topic_path, data_bytes)
            print(f"Published: {data_str}")
            
            # Sleep to simulate real-time stream
            time.sleep(random.uniform(0.5, 2.0))

    except KeyboardInterrupt:
        print("Stopped publishing.")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    publish_messages()

