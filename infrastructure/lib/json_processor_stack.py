from aws_cdk import (
    Stack,
    aws_lambda as _lambda,
    aws_apigateway as apigateway,
    aws_dynamodb as dynamodb,
    aws_iam as iam,
)
from constructs import Construct

class JsonProcessorStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs):
        super().__init__(scope, construct_id, **kwargs)

        table = dynamodb.Table(
            self, "JsonEventsTable",
            partition_key=dynamodb.Attribute(name="PK", type=dynamodb.AttributeType.STRING),
            time_to_live_attribute="ttl",
            removal_policy=cdk.RemovalPolicy.DESTROY
        )

        lambda_process = _lambda.Function(
            self, "ProcessJsonFunction",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="handler.handler",
            code=_lambda.Code.from_asset("../lambdas/process_json"),
            environment={
                "DDB_TABLE": table.table_name
            },
            timeout=cdk.Duration.seconds(10)
        )

        lambda_delete = _lambda.Function(
            self, "HandleDeletionFunction",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="handler.handler",
            code=_lambda.Code.from_asset("../lambdas/handle_deletion"),
            environment={
                "DDB_TABLE": table.table_name
            },
            timeout=cdk.Duration.seconds(10)
        )

        table.grant_read_write_data(lambda_process)
        table.grant_read_data(lambda_delete)

        lambda_delete.add_event_source_mapping("DDBStreamTrigger",
            event_source_arn=table.table_stream_arn,
            starting_position=_lambda.StartingPosition.LATEST
        )

        api = apigateway.LambdaRestApi(
            self, "JsonApiEndpoint",
            handler=lambda_process,
            proxy=False
        )

        items = api.root.add_resource("submit")
        items.add_method("POST")
