import json
import random

import boto3

table = boto3.resource("dynamodb").Table("CloudFacts")
TOTAL_FACTS = 5

def lambda_handler(event, context):
    fact_id = f"{random.randint(1, TOTAL_FACTS):02d}"
    item = table.get_item(Key={"FactID": fact_id})["Item"]
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"fact": item["Fact"]}),
    }