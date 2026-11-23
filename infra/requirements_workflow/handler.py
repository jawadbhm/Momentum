import logging

from pydantic import ValidationError

from .models import WorkspaceInput
from .pipeline import BedrockRunner, BedrockSettings, run_workflow

logger = logging.getLogger(__name__)


def handler(event, _context):
    try:
        request = WorkspaceInput.model_validate(event)
    except ValidationError:
        return {"error": "Provide a stakeholder request and optional follow-up within the length limits."}
    try:
        return run_workflow(request, BedrockRunner(BedrockSettings.from_env()))
    except Exception as error:
        # Log the failure class only. Stakeholder text can be confidential.
        logger.error("Requirements workflow failed: %s", type(error).__name__)
        return {"error": "The model run could not finish. Retry with a shorter request if the problem continues."}
