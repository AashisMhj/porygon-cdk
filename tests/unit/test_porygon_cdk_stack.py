import aws_cdk as core
import aws_cdk.assertions as assertions

from porygon_cdk.porygon_cdk_stack import PorygonCdkStack

# example tests. To run these tests, uncomment this file along with the example
# resource in porygon_cdk/porygon_cdk_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = PorygonCdkStack(app, "porygon-cdk")
    template = assertions.Template.from_stack(stack)

#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
