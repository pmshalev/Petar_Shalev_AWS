import os
import json
import boto3
import time

dynamodb = boto3.resource("dynamodb")
ses = boto3.client("ses")
table = dynamodb.Table(os.environ["DDB_TABLE"])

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
    try:
        body = json.loads(event["body"])
        if body.get("valid") is True:
            send_email("Valid JSON Received", json.dumps(body, indent=2))
            return {"statusCode": 200, "body": "Email sent for valid JSON"}
        else:
            timestamp = int(time.time())
            ttl = timestamp + 1800  # 30 minutes
            item = {
                "PK": f"InvalidEvent#{timestamp}",
                "timestamp": timestamp,
                "body": json.dumps(body),
                "ttl": ttl
            }
            table.put_item(Item=item)
            return {"statusCode": 200, "body": "Invalid JSON stored in DynamoDB"}
    except Exception as e:
        print(f"Error: {e}")
        return {"statusCode": 500, "body": "Internal Server Error"}
