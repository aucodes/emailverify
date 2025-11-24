"""Azure Communication Service email helper."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, Iterable, Mapping, Optional, Union

from azure.communication.email import EmailClient
from jinja2 import Environment, PackageLoader, select_autoescape


class EmailTemplateName(str, Enum):
    """Supported, versioned email templates."""

    ACCESS_REQUESTED = "access_requested"
    ACCESS_GRANTED = "access_granted"
    ACCESS_REJECTED = "access_rejected"


class EmailTemplateRenderer:
    """Render HTML and subject lines for email notifications."""

    SUBJECTS = {
        EmailTemplateName.ACCESS_REQUESTED: "Access requested: {resource_name}",
        EmailTemplateName.ACCESS_GRANTED: "{requestor} now has access to {resource_name}",
        EmailTemplateName.ACCESS_REJECTED: "Access request rejected for {requestor}",
    }

    def __init__(self) -> None:
        self._env = Environment(
            loader=PackageLoader("api.libs.email", "templates"),
            autoescape=select_autoescape(["html", "xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def render_subject(
        self, template: EmailTemplateName, context: Mapping[str, Any]
    ) -> str:
        subject_template = self.SUBJECTS[template]
        return subject_template.format(**context)

    def render_body(self, template: EmailTemplateName, context: Mapping[str, Any]) -> str:
        jinja_template = self._env.get_template(f"{template.value}.j2")
        return jinja_template.render(**context)


class EmailService:
    """Wraps Azure Communication Service EmailClient with template helpers."""

    def __init__(
        self,
        connection_string: str,
        sender_address: str,
        default_recipients: Optional[Iterable[str]] = None,
        client: Optional[EmailClient] = None,
        renderer: Optional[EmailTemplateRenderer] = None,
    ) -> None:
        self._client = client or EmailClient.from_connection_string(connection_string)
        self._sender_address = sender_address
        self._default_recipients = list(default_recipients or [])
        self._renderer = renderer or EmailTemplateRenderer()

    def _build_message(
        self,
        *,
        recipients: Optional[Iterable[str]],
        template: EmailTemplateName,
        context: Mapping[str, Any],
    ) -> Dict[str, Any]:
        context_with_defaults = _ensure_context(context)
        to_addresses = list(recipients or self._default_recipients)
        if not to_addresses:
            raise ValueError("No recipients provided for email send.")

        return {
            "senderAddress": self._sender_address,
            "recipients": {"to": [{"address": addr} for addr in to_addresses]},
            "content": {
                "subject": self._renderer.render_subject(template, context_with_defaults),
                "html": self._renderer.render_body(template, context_with_defaults),
            },
        }

    def send_templated_email(
        self,
        *,
        recipients: Optional[Iterable[str]],
        template: EmailTemplateName,
        context: Union["EmailContext", Mapping[str, Any]],
    ) -> Dict[str, Any]:
        """
        Render a template and send it using ACS.

        Returns Azure poller result metadata (includes message id/state).
        """

        normalized_context = _normalize_context(context)
        message = self._build_message(
            recipients=recipients,
            template=template,
            context=normalized_context,
        )
        poller = self._client.begin_send(message)
        result = poller.result()
        return {
            "message_id": getattr(result, "id", None) or result.get("message_id"),
            "status": getattr(result, "status", None) or result.get("status"),
        }


@dataclass(frozen=True)
class EmailContext:
    """Typed structure callers can use instead of raw dicts."""

    requestor: str
    resource_name: str
    approver: str = "system"
    environment: str = "v1"
    rejection_reason: Optional[str] = None
    granted_by: Optional[str] = None
    extra: Dict[str, Any] = field(default_factory=dict)

    def to_payload(self) -> Dict[str, Any]:
        data = asdict(self)
        extra = data.pop("extra", {})
        payload = {k: v for k, v in data.items() if v is not None}
        payload.update(extra)
        return payload


ContextInput = Union[EmailContext, Mapping[str, Any]]


def _normalize_context(context: ContextInput) -> Dict[str, Any]:
    """Convert dataclass or mapping inputs into a finalized dict."""

    if isinstance(context, EmailContext):
        base = context.to_payload()
    else:
        base = dict(context)
    return _ensure_context(base)


def _ensure_context(context: Mapping[str, Any]) -> Dict[str, Any]:
    """Apply defaults so templates never blow up if optional keys missing."""

    defaults = {
        "requestor": "Unknown requestor",
        "resource_name": "requested resource",
        "approver": "system",
        "environment": "v1",
    }
    merged = {**defaults, **context}
    return merged


