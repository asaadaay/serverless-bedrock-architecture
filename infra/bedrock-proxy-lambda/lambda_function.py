import json, boto3, os, logging
from botocore.exceptions import ClientError

MODEL_ID = os.getenv("MODEL_ID")
ENDPOINT = os.environ["BEDROCK_ENDPOINT"] 

brt = boto3.client(
    "bedrock-runtime",
    endpoint_url=ENDPOINT
)

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    try:
        payload: dict = json.loads(event.get("body", "{}"))
    except:
        return {
            "statusCode": 400,
            "body": json.dumps({"message": "Invalid JSON"})
        }

    text = payload.get("inputText")

    if not text:
        return {
            "statusCode": 400,
            "body": json.dumps({"message": "input missing"})
        }
    
    try:
        resp = brt.invoke_model(
            body=json.dumps({"inputText": text}),
            contentType="application/json",
            modelId=MODEL_ID
        )

        raw_json = resp["body"].read().decode("utf-8")
        parsed = json.loads(raw_json) 
        parsed_results =  parsed["results"][0]

        response_body = {
            "inputTextTokenCount": parsed["inputTextTokenCount"],
            "tokenCount": parsed_results["tokenCount"],
            "outputText": parsed_results["outputText"],
            "completionReason": parsed_results["completionReason"]
        }

    except ClientError as e:
        logger.error(msg="Bedrock invocation failed", exc_info=e)

        return {
            "statusCode": 502,
            "body": json.dumps({"message": "Model invocation error"})
        }

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(response_body)
    }





