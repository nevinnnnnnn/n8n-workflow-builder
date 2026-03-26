"""Workflow generator that creates n8n workflow JSON."""

import json
from typing import Optional
from .node_templates import NodeTemplates
from .question_engine import WorkflowRequirements


class WorkflowGenerator:
    """Generates n8n workflow JSON from requirements."""

    def __init__(self):
        self.templates = NodeTemplates()
        self.nodes: list[dict] = []
        self.connections: dict = {}

    def generate(self, requirements: WorkflowRequirements) -> dict:
        """Generate complete n8n workflow from requirements."""
        self.nodes = []
        self.connections = {}

        # Create trigger node
        trigger_node = self._create_trigger(requirements)
        self.nodes.append(trigger_node)
        last_node = trigger_node

        # Create action nodes
        for action in requirements.actions:
            action_node = self._create_action_node(action)
            if action_node:
                self.nodes.append(action_node)
                self._connect(last_node['name'], action_node['name'])
                last_node = action_node

        # Create integration nodes
        for integration in requirements.integrations:
            integration_node = self._create_integration_node(integration)
            if integration_node:
                self.nodes.append(integration_node)
                self._connect(last_node['name'], integration_node['name'])
                last_node = integration_node

        # Create notification nodes
        for notification in requirements.notifications:
            notify_node = self._create_notification_node(notification)
            if notify_node:
                self.nodes.append(notify_node)
                self._connect(last_node['name'], notify_node['name'])
                last_node = notify_node

        # Add conditions if any
        if requirements.conditions:
            condition_node = self._create_condition_node(requirements.conditions[0])
            if condition_node:
                # Insert condition after trigger
                self.nodes.insert(1, condition_node)
                self.connections = {}  # Reset connections
                # Rebuild connections with condition in mind
                self._rebuild_connections_with_condition(requirements)

        # Build final workflow structure
        workflow = {
            "name": self._generate_workflow_name(requirements),
            "nodes": self.nodes,
            "connections": self.connections,
            "settings": {
                "executionOrder": "v1"
            },
            "staticData": None,
            "tags": ["auto-generated"],
            "triggerCount": 1,
            "updatedAt": self.templates._get_timestamp(),
            "versionId": self.templates._generate_id()
        }

        return workflow

    def _create_trigger(self, requirements: WorkflowRequirements) -> dict:
        """Create appropriate trigger node based on requirements."""
        trigger_type = requirements.trigger_type

        if trigger_type == "schedule":
            cron = requirements.trigger_details.get('cron', '0 9 * * *')
            return self.templates.create_schedule_trigger(cron)
        elif trigger_type == "webhook":
            method = requirements.trigger_details.get('method', 'GET')
            return self.templates.create_webhook_trigger(method)
        elif trigger_type == "github":
            return self.templates.create_webhook_trigger('POST', 'github-webhook')
        else:
            return self.templates.create_manual_trigger()

    def _create_action_node(self, action: dict) -> Optional[dict]:
        """Create an action node based on action type."""
        action_type = action.get('type', '')

        if action_type == 'http':
            return self.templates.create_http_request_node(
                method=action.get('method', 'GET'),
                url=action.get('url', ''),
                name=action.get('name', 'HTTP Request')
            )
        elif action_type == 'code':
            return self.templates.create_code_node(
                code=action.get('code', 'return items;'),
                name=action.get('name', 'Code')
            )
        elif action_type == 'email':
            return self.templates.create_email_node(
                service=action.get('service', 'smtp'),
                to=action.get('to', ''),
                subject=action.get('subject', ''),
                body=action.get('body', '')
            )

        return None

    def _create_integration_node(self, integration: dict) -> Optional[dict]:
        """Create an integration node based on integration type."""
        int_type = integration.get('type', '')

        if int_type == 'slack':
            return self.templates.create_slack_node(
                channel=integration.get('channel', ''),
                message=integration.get('message', 'Workflow notification')
            )
        elif int_type == 'discord':
            return self.templates.create_discord_node(
                webhook_url=integration.get('webhook_url', ''),
                message=integration.get('message', 'Workflow notification')
            )
        elif int_type == 'telegram':
            return self.templates.create_telegram_node(
                chat_id=integration.get('chat_id', ''),
                message=integration.get('message', 'Workflow notification')
            )
        elif int_type == 'notion':
            return self.templates.create_notion_node(
                operation=integration.get('operation', 'create'),
                database_id=integration.get('database_id', '')
            )
        elif int_type == 'github':
            return self.templates.create_github_node(
                operation=integration.get('operation', 'list'),
                repository=integration.get('repository', '')
            )
        elif int_type == 'google_sheets':
            # Google Sheets requires specific setup, create HTTP request as placeholder
            return self.templates.create_http_request_node(
                method='POST',
                url=f"https://sheets.googleapis.com/v4/spreadsheets/{integration.get('sheet_id', '')}",
                name='Google Sheets'
            )

        return None

    def _create_notification_node(self, notification: dict) -> Optional[dict]:
        """Create a notification node for error handling."""
        notify_type = notification.get('type', '')
        method = notification.get('method', '')

        if notify_type == 'error':
            if 'slack' in method.lower():
                return self.templates.create_slack_node(
                    channel='#alerts',
                    message='⚠️ Workflow Error: {{ $json.error }}'
                )
            elif 'email' in method.lower():
                return self.templates.create_email_node(
                    to='admin@example.com',
                    subject='Workflow Error Alert',
                    body='An error occurred: {{ $json.error }}'
                )

        return None

    def _create_condition_node(self, condition: dict) -> Optional[dict]:
        """Create a condition/IF node."""
        description = condition.get('description', '')
        return self.templates.create_if_node(
            condition=description,
            name='Condition'
        )

    def _connect(self, from_node: str, to_node: str):
        """Create a connection between two nodes."""
        if from_node not in self.connections:
            self.connections[from_node] = {"main": [[]]}

        self.connections[from_node]["main"][0].append({
            "node": to_node,
            "type": "main",
            "index": 0
        })

    def _rebuild_connections_with_condition(self, requirements: WorkflowRequirements):
        """Rebuild connections when a condition node is present."""
        self.connections = {}

        if len(self.nodes) < 2:
            return

        # Connect trigger to condition
        self._connect(self.nodes[0]['name'], self.nodes[1]['name'])

        # Connect condition to rest of nodes
        for i in range(1, len(self.nodes) - 1):
            self._connect(self.nodes[i]['name'], self.nodes[i + 1]['name'])

    def _generate_workflow_name(self, requirements: WorkflowRequirements) -> str:
        """Generate a descriptive workflow name."""
        if requirements.description:
            # Create a clean name from description
            name = requirements.description[:50]
            # Remove special characters
            name = ''.join(c if c.isalnum() or c in ' -' else '' for c in name)
            return name.strip().title()
        return "Auto-Generated Workflow"

    def to_json(self, workflow: dict, indent: int = 2) -> str:
        """Convert workflow to JSON string."""
        return json.dumps(workflow, indent=indent)

    def save_workflow(self, workflow: dict, filename: str):
        """Save workflow to a JSON file."""
        with open(filename, 'w') as f:
            f.write(self.to_json(workflow))
