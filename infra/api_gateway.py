from aws_cdk import (
    aws_apigateway as api_gateway
)
from constructs import Construct

from infra.config import api_gateway_config

class APIGateway(Construct):
    def __init__(self, scope: Construct, construct_id: str, stack_name, bedrock_proxy_lambda, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        rest_api = api_gateway.RestApi(
            self,
            f"{stack_name}-api",
            endpoint_configuration=api_gateway.EndpointConfiguration(
                types=[api_gateway.EndpointType.REGIONAL]
            ),
            rest_api_name=f"{stack_name}-api"
        )

        usage_plan = rest_api.add_usage_plan(
            f"{stack_name}-api-usage-plan",
            api_stages=[
                api_gateway.UsagePlanPerApiStage(
                    api=rest_api,
                    stage=rest_api.deployment_stage
                )
            ],
            description=f"{stack_name}-api-usage-plan",
            name=f"{stack_name}-api-usage-plan",
            throttle=api_gateway.ThrottleSettings(
                rate_limit=api_gateway_config["rate-limit"],
                burst_limit=api_gateway_config["burst-limit"]
            ),
            quota=api_gateway.QuotaSettings(
                limit=api_gateway_config["limit"],
                period=api_gateway.Period.DAY
            )
        )

        api_key = api_gateway.ApiKey(
            self,
            f"{stack_name}-api-key",
            api_key_name="BedrockAPIKey",
            description=f"{stack_name}-api-key"
        )

        usage_plan.add_api_key(api_key)

        bedrock_resource = rest_api.root.add_resource(
            path_part="bedrock"
        )

        # TODO: Add custom json schema model
        bedrock_resource.add_method(
            http_method="POST",
            integration=api_gateway.LambdaIntegration(
                handler=bedrock_proxy_lambda,
                proxy=True
            ),
            api_key_required=True,
            request_validator=api_gateway.RequestValidator(
                self,
                f"{stack_name}-request-validator",
                rest_api=rest_api,
                request_validator_name=f"{stack_name}-request-validator",
                validate_request_body=True,
                validate_request_parameters=False
            ),
            request_models={
                "application/json" : api_gateway.Model.EMPTY_MODEL
            }
        )

