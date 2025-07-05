
# Serverless Bedrock Architecture
Implementation of a secure serverless architecture for invoking text based models on Amazon Bedrock.

![Architecture Diagram](architecture_diagram.png)

## Prerequisites
- Enable access for a foundational model on Bedrock.

## Deployment commands

Activate virtual environment:
```
$ source .venv/bin/activate
```

Install required dependencies:
```
$ pip install -r requirements.txt
```

CDK deployment related commands:
```
# Emit the synthesized CloudFormation template
$ cdk synth --context stack=serverless-bedrock

# Deploy the stack
$ cdk deploy --context stack=serverless-bedrock

# Compare deployed stack with current state
$ cdk diff --context stack=serverless-bedrock

# Delete stack
$ cdk destroy --context stack=serverless-bedrock
```