"""
Cadence — draft function.
Receives {"system": "...", "messages": [{"role": "user", "content": "..."}]}
and returns {"text": "..."} from Amazon Bedrock (Nova Lite, Converse API).
Deployed as a Lambda with a public Function URL (CORS enabled). Region: us-east-1.
boto3 ships with the Lambda Python runtime, so there are no dependencies to bundle.
"""

import json
import base64
import boto3

# Nova Lite works on-demand with this plain ID in us-east-1.
# If you ever see: "...on-demand throughput isn't supported. Retry with an
# inference profile...", change this to:  us.amazon.nova-lite-v1:0
MODEL_ID = "amazon.nova-lite-v1:0"

bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")


def lambda_handler(event, context):
    try:
        raw = event.get("body") or "{}"
        if event.get("isBase64Encoded"):
            raw = base64.b64decode(raw).decode("utf-8")
        data = json.loads(raw)

        system_text = data.get("system", "")
        messages_in = data.get("messages", [])

        # Converse wants each message's content as a list of blocks.
        messages = [
            {"role": m["role"], "content": [{"text": m["content"]}]}
            for m in messages_in
        ]

        kwargs = {
            "modelId": MODEL_ID,
            "messages": messages,
            "inferenceConfig": {"maxTokens": 1000, "temperature": 0.7},
        }
        if system_text:
            kwargs["system"] = [{"text": system_text}]

        resp = bedrock.converse(**kwargs)
        text = resp["output"]["message"]["content"][0]["text"]

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"text": text}),
        }

    except Exception as e:
        # Log the real error to CloudWatch; return a generic message so the
        # public endpoint doesn't leak internal detail to callers.
        print("Cadence Lambda error:", repr(e))
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Something went wrong generating that."}),
        }
