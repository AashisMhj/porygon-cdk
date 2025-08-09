#!/usr/bin/env python3
import os

import aws_cdk as cdk

from porygon_cdk.porygon_cdk_stack import PorygonCdkStack
from dotenv import load_dotenv

load_dotenv()

app = cdk.App()
PorygonCdkStack(app, "PorygonCdkStack",env=cdk.Environment(account=os.getenv('CDK_ACCOUNT_ID'),region=os.getenv('CDK_DEFAULT_REGION')),)

app.synth()
