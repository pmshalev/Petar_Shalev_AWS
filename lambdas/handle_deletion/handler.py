import os
import json
import boto3
import time

ses = boto3.client("ses")

def send_email(subject, body):
    ses.send_email(
        Source="pmshalev@gmail.com",
        Destination={"ToAddresses": ["pmshalev@gmail.com"]},
        Message={
            "Subject": {"Data": subject},
            "Body": {"Text": {"Data": body}}
        }
    )

def handler(event, context):
    for record in event.get("Records", []):
        if record["eventName"] == "REMOVE":
            old_image = record["dynamodb"]["OldImage"]
            timestamp = int(old_image["timestamp"]["N"])
            now = int(time.time())
            stayed_seconds = now - timestamp
            body = f"Item stayed in table for {stayed_seconds} seconds."
            send_email("DynamoDB TTL Deletion", body)
