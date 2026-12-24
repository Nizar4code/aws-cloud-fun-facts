import json
import random

CLOUD_FACTS = [
    "Amazon S3 diluncurkan pada Maret 2006.",
    "Setiap Region AWS punya minimal tiga Availability Zone.",
    "Satu eksekusi fungsi Lambda standar maksimal 15 menit.",
]

def lambda_handler(event, context):
    fact = random.choice(CLOUD_FACTS)
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"fact": fact}),
    }