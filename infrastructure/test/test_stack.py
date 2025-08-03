import aws_cdk as cdk
from infrastructure.lib.json_processor_stack import JsonProcessorStack
import pytest

def test_stack_snapshot():
    app = cdk.App()
    stack = JsonProcessorStack(app, "TestStack")
    template = cdk.assertions.Template.from_stack(stack)
    template.resource_count_is("AWS::Lambda::Function", 2)
    template.resource_count_is("AWS::DynamoDB::Table", 1)
    template.resource_count_is("AWS::ApiGateway::RestApi", 1)
