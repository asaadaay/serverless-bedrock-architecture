#!/usr/bin/env python3
import os
import aws_cdk as cdk

from infra.stack import ServerlessBedrockArchitectureStack


app = cdk.App()
stack_name = app.node.try_get_context("stack")

ServerlessBedrockArchitectureStack(
    app,
    stack_name, 
    stack_name=stack_name,
)

app.synth()
