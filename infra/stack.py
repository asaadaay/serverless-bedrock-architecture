from aws_cdk import (
    Stack,
)
from constructs import Construct

from infra.vpc import VPC
from infra.lambda_proxy import LambdaProxy
from infra.api_gateway import APIGateway

class ServerlessBedrockArchitectureStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, stack_name, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)
        
        vpc_construct = VPC(
            self,
            "vpc-construct",
            stack_name=stack_name
        )

        lambda_construct = LambdaProxy(
            self,
            "lambda-construct",
            stack_name=stack_name,
            vpc=vpc_construct.vpc,
            lambda_sg=vpc_construct.lambda_sg,
            bedrock_endpoint=vpc_construct.bedrock_endpoint
        )

        APIGateway(
            self,
            "api-gateway-construct",
            stack_name,
            bedrock_proxy_lambda=lambda_construct.bedrock_proxy_lambda
        )






