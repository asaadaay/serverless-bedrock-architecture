from aws_cdk import (
    aws_ec2 as ec2,
    Fn
)
from constructs import Construct

from infra.config import vpc_config
from infra.config import subnets_config

class VPC(Construct):
    def __init__(self, scope: Construct, construct_id: str, stack_name, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        subnet_configs=[]
        for subnet in subnets_config:
            subnet_configs.append(
                ec2.SubnetConfiguration(
                    name=f"{stack_name}-{subnet["name"]}-subnet",
                    subnet_type=getattr(ec2.SubnetType, subnet["type"]),
                    cidr_mask=24
                )
            )

        self.vpc = ec2.Vpc(
            self, 
            f"{stack_name}-vpc",
            cidr=vpc_config["cidr"], 
            enable_dns_hostnames=True,
            enable_dns_support=True,
            nat_gateways=2,
            max_azs=2,
            subnet_configuration=subnet_configs,
            vpc_name=f"{stack_name}-vpc"
        )

        self.lambda_sg = ec2.SecurityGroup(
            self,
            f"{stack_name}-proxy-lambda-sg",
            vpc=self.vpc,
            description=f"{stack_name}-proxy-lambda-sg",
            security_group_name=f"{stack_name}-proxy-lambda-sg"
        )

        interface_endpoint_sg = ec2.SecurityGroup(
            self,
            f"{stack_name}-endpoint-sg",
            vpc=self.vpc,
            description=f"{stack_name}-endpoint-sg",
            security_group_name=f"{stack_name}-endpoint-sg"
        )

        interface_endpoint_sg.add_ingress_rule(
            peer=ec2.Peer.security_group_id(self.lambda_sg.security_group_id),
            connection=ec2.Port.tcp(443)
        )

        interface_vpc_endpoint = ec2.InterfaceVpcEndpoint(
            self,
            f"{stack_name}-endpoint",
            vpc=self.vpc,
            service=ec2.InterfaceVpcEndpointAwsService.BEDROCK_RUNTIME,
            subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_WITH_NAT),
            security_groups=[interface_endpoint_sg]
        )

        host_and_dns  = Fn.select(0, interface_vpc_endpoint.vpc_endpoint_dns_entries)
        self.bedrock_endpoint   = Fn.select(1, Fn.split(":", host_and_dns))


