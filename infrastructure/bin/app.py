#!/usr/bin/env python3
import aws_cdk as cdk
from infrastructure.lib.json_processor_stack import JsonProcessorStack

app = cdk.App()
JsonProcessorStack(app, "JsonProcessorStack")
app.synth()
