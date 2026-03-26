"""n8n node templates for common workflow patterns."""

import uuid
from typing import Any, Optional
from datetime import datetime


class NodeTemplates:
    """Templates for creating n8n nodes."""

    @staticmethod
    def _generate_id() -> str:
        """Generate a unique node ID."""
        return str(uuid.uuid4())

    @staticmethod
    def _get_timestamp() -> str:
        """Get current timestamp for node metadata."""
        return datetime.now().isoformat()

    @classmethod
    def create_schedule_trigger(cls, cron_expression: str = "0 9 * * *") -> dict:
        """Create a schedule/cron trigger node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "rule": {
                    "interval": [
                        {
                            "field": "cronExpression",
                            "expression": cron_expression
                        }
                    ]
                }
            },
            "id": node_id,
            "name": "Schedule Trigger",
            "type": "n8n-nodes-base.scheduleTrigger",
            "typeVersion": 1.2,
            "position": [250, 300],
            "notes": f"Runs on schedule: {cron_expression}"
        }

    @classmethod
    def create_webhook_trigger(cls, method: str = "GET", path: str = "webhook") -> dict:
        """Create a webhook trigger node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "httpMethod": method,
                "path": path,
                "responseMode": "onReceived",
                "options": {}
            },
            "id": node_id,
            "name": "Webhook Trigger",
            "type": "n8n-nodes-base.webhook",
            "typeVersion": 2,
            "position": [250, 300],
            "notes": f"Webhook endpoint: {method} /{path}"
        }

    @classmethod
    def create_manual_trigger(cls) -> dict:
        """Create a manual trigger node."""
        node_id = cls._generate_id()
        return {
            "parameters": {},
            "id": node_id,
            "name": "Manual Trigger",
            "type": "n8n-nodes-base.manualTrigger",
            "typeVersion": 1,
            "position": [250, 300],
            "notes": "Manually triggered workflow"
        }

    @classmethod
    def create_http_request_node(cls, method: str = "GET", url: str = "",
                                  name: str = "HTTP Request") -> dict:
        """Create an HTTP request node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "method": method,
                "url": url,
                "sendQuery": True,
                "queryParameters": [],
                "sendHeaders": True,
                "headerParameters": [],
                "sendBody": False,
                "options": {}
            },
            "id": node_id,
            "name": name,
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.2,
            "position": [450, 300],
            "notes": f"{method} request to {url}"
        }

    @classmethod
    def create_email_node(cls, service: str = "smtp", to: str = "",
                          subject: str = "", body: str = "",
                          smtp_host: str = "", smtp_port: int = 587) -> dict:
        """Create an email node (SMTP or Gmail)."""
        node_id = cls._generate_id()
        node_type = "n8n-nodes-base.gmail" if service.lower() == "gmail" else "n8n-nodes-base.emailSend"

        if service.lower() == "gmail":
            parameters = {
                "to": to,
                "subject": subject,
                "message": body,
                "options": {}
            }
        else:
            parameters = {
                "fromEmail": "",
                "to": to,
                "subject": subject,
                "text": body,
                "options": {}
            }

        return {
            "parameters": parameters,
            "id": node_id,
            "name": f"Send {'Gmail' if service.lower() == 'gmail' else 'Email'}",
            "type": node_type,
            "typeVersion": 1,
            "position": [650, 300],
            "notes": f"Email to {to}"
        }

    @classmethod
    def create_code_node(cls, code: str = "return items;",
                         name: str = "Code") -> dict:
        """Create a code/function node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "jsCode": code
            },
            "id": node_id,
            "name": name,
            "type": "n8n-nodes-base.code",
            "typeVersion": 2,
            "position": [450, 300],
            "notes": "Custom JavaScript code"
        }

    @classmethod
    def create_if_node(cls, condition: str = "",
                       name: str = "IF") -> dict:
        """Create an IF/condition node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "conditions": {
                    "boolean": [
                        {
                            "value": condition if condition else True
                        }
                    ]
                }
            },
            "id": node_id,
            "name": name,
            "type": "n8n-nodes-base.if",
            "typeVersion": 2,
            "position": [450, 300],
            "notes": f"Condition: {condition}"
        }

    @classmethod
    def create_slack_node(cls, channel: str = "", message: str = "") -> dict:
        """Create a Slack notification node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "channel": channel,
                "text": message,
                "otherOptions": {}
            },
            "id": node_id,
            "name": "Slack Notify",
            "type": "n8n-nodes-base.slack",
            "typeVersion": 2,
            "position": [650, 300],
            "notes": f"Slack message to {channel}"
        }

    @classmethod
    def create_discord_node(cls, webhook_url: str = "", message: str = "") -> dict:
        """Create a Discord notification node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "url": webhook_url,
                "content": message,
                "options": {}
            },
            "id": node_id,
            "name": "Discord Notify",
            "type": "n8n-nodes-base.discord",
            "typeVersion": 1,
            "position": [650, 300],
            "notes": "Discord webhook notification"
        }

    @classmethod
    def create_telegram_node(cls, chat_id: str = "", message: str = "") -> dict:
        """Create a Telegram notification node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "chatId": chat_id,
                "text": message,
                "additionalFields": {}
            },
            "id": node_id,
            "name": "Telegram Notify",
            "type": "n8n-nodes-base.telegram",
            "typeVersion": 1,
            "position": [650, 300],
            "notes": f"Telegram message to {chat_id}"
        }

    @classmethod
    def create_set_node(cls, values: list[dict] = None,
                        name: str = "Set") -> dict:
        """Create a set node for defining variables."""
        node_id = cls._generate_id()
        values = values or []
        return {
            "parameters": {
                "values": {
                    "string": values
                }
            },
            "id": node_id,
            "name": name,
            "type": "n8n-nodes-base.set",
            "typeVersion": 3.2,
            "position": [450, 300],
            "notes": "Set variables/values"
        }

    @classmethod
    def create_notion_node(cls, operation: str = "create",
                           database_id: str = "") -> dict:
        """Create a Notion integration node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "operation": operation,
                "databaseId": database_id,
                "options": {}
            },
            "id": node_id,
            "name": "Notion",
            "type": "n8n-nodes-base.notion",
            "typeVersion": 1,
            "position": [650, 300],
            "notes": f"Notion {operation} operation"
        }

    @classmethod
    def create_github_node(cls, operation: str = "list",
                           repository: str = "") -> dict:
        """Create a GitHub integration node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "operation": operation,
                "repository": repository,
                "options": {}
            },
            "id": node_id,
            "name": "GitHub",
            "type": "n8n-nodes-base.github",
            "typeVersion": 1,
            "position": [650, 300],
            "notes": f"GitHub {operation} on {repository}"
        }

    @classmethod
    def create_merge_node(cls, mode: str = "append",
                          name: str = "Merge") -> dict:
        """Create a merge node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "mode": mode,
                "options": {}
            },
            "id": node_id,
            "name": name,
            "type": "n8n-nodes-base.merge",
            "typeVersion": 3,
            "position": [650, 300],
            "notes": f"Merge mode: {mode}"
        }

    @classmethod
    def create_switch_node(cls, property_name: str = "",
                           name: str = "Switch") -> dict:
        """Create a switch/routing node."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "dataType": "string",
                "property": property_name,
                "rules": [
                    {
                        "value": "",
                        "output": 1
                    }
                ],
                "options": {}
            },
            "id": node_id,
            "name": name,
            "type": "n8n-nodes-base.switch",
            "typeVersion": 2,
            "position": [450, 300],
            "notes": f"Switch on property: {property_name}"
        }

    @classmethod
    def create_error_trigger(cls) -> dict:
        """Create an error trigger node."""
        node_id = cls._generate_id()
        return {
            "parameters": {},
            "id": node_id,
            "name": "Error Trigger",
            "type": "n8n-nodes-base.errorTrigger",
            "typeVersion": 1,
            "position": [250, 300],
            "notes": "Triggered on workflow error"
        }

    @classmethod
    def create_sticky_note(cls, content: str = "",
                           position: list = None) -> dict:
        """Create a sticky note for documentation."""
        node_id = cls._generate_id()
        return {
            "parameters": {
                "content": content,
                "height": 200,
                "width": 300
            },
            "id": node_id,
            "name": "Sticky Note",
            "type": "n8n-nodes-base.stickyNote",
            "typeVersion": 1,
            "position": position or [250, 500],
            "notes": content
        }
