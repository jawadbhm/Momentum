from aws_cdk import (
    Stack,
    Duration,
    RemovalPolicy,
    aws_lambda as lambda_,
    aws_apigateway as apigw,
    aws_dynamodb as dynamodb,
    aws_events as events,
    aws_events_targets as targets,
    aws_iam as iam,
    aws_logs as logs,
)
from constructs import Construct
import os


class InfraStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # ========================================
        # DynamoDB Table - Single Table Design
        # ========================================
        table = dynamodb.Table(
            self,
            "MomentumMainTable",
            table_name="momentum-main",
            partition_key=dynamodb.Attribute(
                name="PK", type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(name="SK", type=dynamodb.AttributeType.STRING),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.DESTROY,  # For dev/hackathon
            time_to_live_attribute="ttl",
            point_in_time_recovery=False,  # Keep costs at $0
        )

        # GSI-1 for cross-user queries (tasks by deadline, drafts by status)
        table.add_global_secondary_index(
            index_name="GSI1",
            partition_key=dynamodb.Attribute(
                name="GSI1PK", type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name="GSI1SK", type=dynamodb.AttributeType.STRING
            ),
            projection_type=dynamodb.ProjectionType.ALL,
        )

        # ========================================
        # Lambda Layer for Shared Dependencies
        # ========================================
        # Create a layer with the agents code (updated package structure)
        agents_layer = lambda_.LayerVersion(
            self,
            "AgentsLayer",
            code=lambda_.Code.from_asset(os.path.join(os.path.dirname(__file__), "../agents_layer")),
            compatible_runtimes=[lambda_.Runtime.PYTHON_3_12],
            description="Momentum agents (Decoder, Diplomat, Architect) v2",
        )

        # Common environment variables
        common_env = {
            "TABLE_NAME": table.table_name,
            "BEDROCK_REGION": "us-east-1",
        }

        # ========================================
        # Lambda: webhook_handler
        # ========================================
        webhook_handler = lambda_.Function(
            self,
            "WebhookHandler",
            function_name="momentum-webhook-handler",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="index.handler",
            code=lambda_.Code.from_asset(os.path.join(os.path.dirname(__file__), "../lambda/webhook_handler")),
            timeout=Duration.seconds(30),
            memory_size=128,
            environment={
                **common_env,
                "EVENT_BUS_NAME": "default",
            },
            tracing=lambda_.Tracing.ACTIVE,
            log_retention=logs.RetentionDays.ONE_WEEK,
        )

        # Grant permissions
        table.grant_read_write_data(webhook_handler)
        webhook_handler.add_to_role_policy(
            iam.PolicyStatement(
                actions=["events:PutEvents"],
                resources=[
                    f"arn:aws:events:{self.region}:{self.account}:event-bus/default"
                ],
            )
        )

        # ========================================
        # Lambda: agent_orchestrator
        # ========================================
        agent_orchestrator = lambda_.Function(
            self,
            "AgentOrchestrator",
            function_name="momentum-agent-orchestrator",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="index.handler",
            code=lambda_.Code.from_asset(os.path.join(os.path.dirname(__file__), "../lambda/agent_orchestrator")),
            timeout=Duration.seconds(60),  # Increased for sequential Bedrock calls
            memory_size=256,
            environment=common_env,
            tracing=lambda_.Tracing.ACTIVE,
            log_retention=logs.RetentionDays.ONE_WEEK,
            layers=[agents_layer],
        )

        # Grant permissions
        table.grant_read_write_data(agent_orchestrator)
        agent_orchestrator.add_to_role_policy(
            iam.PolicyStatement(
                actions=["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
                resources=[
                    # Claude 3 Haiku
                    f"arn:aws:bedrock:*::foundation-model/anthropic.claude-3-haiku-20240307-v1:0",
                    # Amazon Nova models (for fallback)
                    "arn:aws:bedrock:*::foundation-model/amazon.nova-micro-v1:0",
                    "arn:aws:bedrock:*::foundation-model/us.amazon.nova-micro-v1:0",
                    f"arn:aws:bedrock:*:{self.account}:inference-profile/us.amazon.nova-micro-v1:0",
                ],
            )
        )

        # ========================================
        # Lambda: calendar_sync
        # ========================================
        calendar_sync = lambda_.Function(
            self,
            "CalendarSync",
            function_name="momentum-calendar-sync",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="index.handler",
            code=lambda_.Code.from_asset(os.path.join(os.path.dirname(__file__), "../lambda/calendar_sync")),
            timeout=Duration.seconds(15),
            memory_size=128,
            environment=common_env,
            tracing=lambda_.Tracing.ACTIVE,
            log_retention=logs.RetentionDays.ONE_WEEK,
        )

        # Grant permissions
        table.grant_read_data(calendar_sync)
        agent_orchestrator.grant_invoke(calendar_sync)

        # ========================================
        # Lambda: drafts_handler
        # ========================================
        drafts_handler = lambda_.Function(
            self,
            "DraftsHandler",
            function_name="momentum-drafts-handler",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="index.handler",
            code=lambda_.Code.from_asset(os.path.join(os.path.dirname(__file__), "../lambda/drafts_handler")),
            timeout=Duration.seconds(15),
            memory_size=128,
            environment=common_env,
            tracing=lambda_.Tracing.ACTIVE,
            log_retention=logs.RetentionDays.ONE_WEEK,
        )
        table.grant_read_data(drafts_handler)

        # ========================================
        # Lambda: tasks_handler
        # ========================================
        tasks_handler = lambda_.Function(
            self,
            "TasksHandler",
            function_name="momentum-tasks-handler",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="index.handler",
            code=lambda_.Code.from_asset(os.path.join(os.path.dirname(__file__), "../lambda/tasks_handler")),
            timeout=Duration.seconds(15),
            memory_size=128,
            environment=common_env,
            tracing=lambda_.Tracing.ACTIVE,
            log_retention=logs.RetentionDays.ONE_WEEK,
        )
        table.grant_read_data(tasks_handler)

        # ========================================
        # Lambda: profile_handler
        # ========================================
        profile_handler = lambda_.Function(
            self,
            "ProfileHandler",
            function_name="momentum-profile-handler",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="index.handler",
            code=lambda_.Code.from_asset(os.path.join(os.path.dirname(__file__), "../lambda/profile_handler")),
            timeout=Duration.seconds(15),
            memory_size=128,
            environment=common_env,
            tracing=lambda_.Tracing.ACTIVE,
            log_retention=logs.RetentionDays.ONE_WEEK,
        )
        table.grant_read_write_data(profile_handler)

        # ========================================
        # EventBridge Rule
        # ========================================
        rule = events.Rule(
            self,
            "MessageReceivedRule",
            event_pattern=events.EventPattern(
                source=["momentum"], detail_type=["message.received"]
            ),
        )
        rule.add_target(targets.LambdaFunction(agent_orchestrator))

        # ========================================
        # API Gateway
        # ========================================
        api = apigw.RestApi(
            self,
            "MomentumApi",
            rest_api_name="momentum-api",
            description="Momentum webhook and dashboard API",
            deploy_options=apigw.StageOptions(
                stage_name="prod",
                tracing_enabled=True,
                # Disable logging to avoid CloudWatch Logs role requirement
                logging_level=apigw.MethodLoggingLevel.OFF,
            ),
        )

        # API Key and Usage Plan
        api_key = api.add_api_key("MomentumApiKey")
        usage_plan = api.add_usage_plan(
            "MomentumUsagePlan",
            name="momentum-usage-plan",
            throttle=apigw.ThrottleSettings(rate_limit=60, burst_limit=100),
        )
        usage_plan.add_api_key(api_key)
        usage_plan.add_api_stage(stage=api.deployment_stage)

        # POST /webhook endpoint
        webhook_resource = api.root.add_resource("webhook")
        webhook_integration = apigw.LambdaIntegration(webhook_handler)
        webhook_resource.add_method(
            "POST",
            webhook_integration,
            api_key_required=False,  # Allow Slack to verify URL without API key
        )

        # GET /drafts endpoint
        drafts_resource = api.root.add_resource("drafts")
        drafts_integration = apigw.LambdaIntegration(drafts_handler)
        drafts_resource.add_method(
            "GET",
            drafts_integration,
            api_key_required=False,  # Allow public access for dashboard
        )
        # Enable CORS
        drafts_resource.add_cors_preflight(
            allow_origins=["*"],
            allow_methods=["GET", "OPTIONS"],
        )

        # GET /tasks endpoint
        tasks_resource = api.root.add_resource("tasks")
        tasks_integration = apigw.LambdaIntegration(tasks_handler)
        tasks_resource.add_method(
            "GET",
            tasks_integration,
            api_key_required=False,
        )
        tasks_resource.add_cors_preflight(
            allow_origins=["*"],
            allow_methods=["GET", "OPTIONS"],
        )

        # GET/PUT /profile endpoint
        profile_resource = api.root.add_resource("profile")
        profile_integration = apigw.LambdaIntegration(profile_handler)
        profile_resource.add_method(
            "GET",
            profile_integration,
            api_key_required=False,
        )
        profile_resource.add_method(
            "PUT",
            profile_integration,
            api_key_required=False,
        )
        profile_resource.add_cors_preflight(
            allow_origins=["*"],
            allow_methods=["GET", "PUT", "OPTIONS"],
        )
