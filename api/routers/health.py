"""Simple health and smoke-test routes."""

from fastapi import APIRouter, Depends

from api.dependencies import get_email_service
from api.libs.email import EmailContext, EmailService, EmailTemplateName

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", summary="Basic health check")
def health_check() -> dict:
    return {"status": "ok"}


@router.post("/email", summary="Send test email to verify ACS config")
def email_health_check(
    email_service: EmailService = Depends(get_email_service),
) -> dict:
    result = email_service.send_templated_email(
        recipients=None,
        template=EmailTemplateName.ACCESS_REQUESTED,
        context=EmailContext(
            requestor="health-check",
            resource_name="email-pipeline",
            approver="system",
            environment="v1",
        ),
    )
    return {"status": "ok", "email": result}


