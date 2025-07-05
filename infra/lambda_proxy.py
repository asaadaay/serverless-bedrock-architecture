from aws_cdk import (
    aws_lambda,
    aws_ec2 as ec2,
    aws_iam as iam,
    Duration
)
from constructs import Construct

from infra.config import lambda_config

class LambdaProxy(Construct):
    def __init__(self, scope: Construct, construct_id: str, stack_name, vpc, lambda_sg, bedrock_endpoint, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        bedrock_proxy_lambda_role = iam.Role(
            self,
            f"{stack_name}-proxy-lambda-role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name("service-role/AWSLambdaVPCAccessExecutionRole")
            ],
            role_name=f"{stack_name}-proxy-lambda-role"
        )

        bedrock_proxy_lambda_role.attach_inline_policy(
            iam.Policy(
                self,
                f"{stack_name}-proxy-lambda-inline-policy",
                statements=[
                    iam.PolicyStatement(
                        actions=["bedrock:InvokeModel"],
                        resources=["arn:aws:bedrock:us-east-1::foundation-model/amazon.titan-text-express-v1"]
                    )
                ]
            )
        )

        self.bedrock_proxy_lambda = aws_lambda.Function(
            self,
            f"{stack_name}-proxy",
            code=aws_lambda.Code.from_asset(path="./infra/bedrock-proxy-lambda"),
            handler="lambda_function.lambda_handler",
            runtime=aws_lambda.Runtime.PYTHON_3_13,
            function_name=f"{stack_name}-proxy",
            memory_size=128,
            role=bedrock_proxy_lambda_role,
            security_groups=[lambda_sg],
            vpc=vpc,
            vpc_subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_WITH_NAT),
            environment={
                "MODEL_ID": lambda_config["model-id"],
                "BEDROCK_ENDPOINT": f"https://{bedrock_endpoint}"
            },
            timeout=Duration.minutes(1)
        )