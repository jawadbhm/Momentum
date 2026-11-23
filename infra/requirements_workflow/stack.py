"""Deploy the business process workflow independently of the original dashboard stack."""

import os
from pathlib import Path

import aws_cdk as cdk
from aws_cdk import aws_iam as iam
from aws_cdk import aws_lambda as lambda_
from aws_cdk import aws_logs as logs


class RequirementsStack(cdk.Stack):
    def __init__(self, scope, construct_id, artifact, team, project, issuer_mode, existing_provider_arn, **kwargs):
        super().__init__(scope, construct_id, **kwargs)
        function = lambda_.Function(
            self,
            "RequirementsFunction",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="requirements_workflow.handler.handler",
            code=lambda_.Code.from_asset(str(artifact)),
            memory_size=512,
            timeout=cdk.Duration.seconds(150),
            log_group=logs.LogGroup(self, "RequirementsLogs", retention=logs.RetentionDays.ONE_WEEK),
        )
        function.add_to_role_policy(iam.PolicyStatement(
            actions=["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
            resources=[
                f"arn:{self.partition}:bedrock:{self.region}:{self.account}:inference-profile/us.amazon.nova-micro-v1:0",
                f"arn:{self.partition}:bedrock:*::foundation-model/amazon.nova-micro-v1:0",
            ],
        ))
        issuer = f"oidc.vercel.com/{team}" if issuer_mode == "team" else "oidc.vercel.com"
        audience = f"https://vercel.com/{team}"
        provider_arn = existing_provider_arn
        if not provider_arn:
            provider_arn = iam.OidcProviderNative(self, "VercelIssuer", url=f"https://{issuer}", client_ids=[audience]).open_id_connect_provider_arn

        role = iam.Role(
            self,
            "VercelInvokeRole",
            assumed_by=iam.WebIdentityPrincipal(provider_arn, conditions={
                "StringEquals": {
                    f"{issuer}:aud": audience,
                    f"{issuer}:sub": f"owner:{team}:project:{project}:environment:production",
                },
            }),
        )
        function.grant_invoke(role)
        cdk.CfnOutput(self, "FunctionName", value=function.function_name)
        cdk.CfnOutput(self, "InvokeRoleArn", value=role.role_arn)


def main():
    app = cdk.App()
    artifact = app.node.try_get_context("lambdaArtifact")
    team = app.node.try_get_context("vercelTeam")
    project = app.node.try_get_context("vercelProject") or "momentum-t55p"
    issuer_mode = app.node.try_get_context("vercelIssuerMode") or "team"
    if not artifact or not Path(artifact).is_file() or not team or issuer_mode not in ("team", "global"):
        raise SystemExit("Provide a built lambdaArtifact, a vercelTeam slug, and (optionally) a team/global vercelIssuerMode.")
    RequirementsStack(
        app, "MomentumRequirementsStack", Path(artifact), team, project, issuer_mode,
        app.node.try_get_context("vercelOidcProviderArn"),
        env=cdk.Environment(account=os.environ.get("CDK_DEFAULT_ACCOUNT"),
                            region=os.environ.get("CDK_DEFAULT_REGION", "us-east-1")),
    )
    app.synth()


if __name__ == "__main__":
    main()
