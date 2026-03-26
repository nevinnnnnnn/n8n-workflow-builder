"""Setup instructions generator for n8n workflows."""

from .question_engine import WorkflowRequirements


class SetupGenerator:
    """Generates setup instructions and configuration files."""

    def generate_setup_guide(self, requirements: WorkflowRequirements,
                             workflow_name: str = "Workflow") -> str:
        """Generate comprehensive setup instructions."""
        guide = []

        guide.append("=" * 70)
        guide.append(f"  n8n WORKFLOW SETUP GUIDE")
        guide.append(f"  Workflow: {workflow_name}")
        guide.append("=" * 70)
        guide.append("")

        # Section 1: Prerequisites
        guide.append("📋 PREREQUISITES")
        guide.append("-" * 70)
        guide.append("")
        guide.append("1. n8n Installation (choose one):")
        guide.append("")
        guide.append("   Option A - Docker (Recommended):")
        guide.append("   ```bash")
        guide.append("   docker run -it --rm \\")
        guide.append("     --name n8n \\")
        guide.append("     -p 5678:5678 \\")
        guide.append("     -v ~/.n8n:/home/node/.n8n \\")
        guide.append("     n8nio/n8n")
        guide.append("   ```")
        guide.append("")
        guide.append("   Option B - npm (Node.js required):")
        guide.append("   ```bash")
        guide.append("   npm install n8n -g")
        guide.append("   n8n start")
        guide.append("   ```")
        guide.append("")
        guide.append("   Option C - n8n Cloud:")
        guide.append("   Visit https://n8n.io/cloud for hosted solution")
        guide.append("")

        # Section 2: Required Credentials
        guide.append("🔐 REQUIRED CREDENTIALS")
        guide.append("-" * 70)
        guide.append("")

        credentials_needed = self._analyze_credentials(requirements)

        if credentials_needed:
            for i, cred in enumerate(credentials_needed, 1):
                guide.append(f"{i}. {cred['name']}")
                guide.append(f"   Type: {cred['type']}")
                guide.append(f"   Setup: {cred['setup']}")
                guide.append("")
        else:
            guide.append("No external credentials required for this workflow.")
            guide.append("")

        # Section 3: n8n Credential Setup
        guide.append("📝 SETTING UP CREDENTIALS IN n8n")
        guide.append("-" * 70)
        guide.append("")
        guide.append("1. Open n8n in your browser (http://localhost:5678)")
        guide.append("2. Go to 'Credentials' in the left sidebar")
        guide.append("3. Click 'Add Credential'")
        guide.append("")

        for cred in credentials_needed:
            guide.append(f"   For {cred['name']}:")
            guide.append(f"   - Select '{cred['n8n_type']}' as credential type")
            guide.append(f"   - Enter your {cred['field']}: <your-{cred['field']}>")
            if cred.get('note'):
                guide.append(f"   - Note: {cred['note']}")
            guide.append("")

        # Section 4: Workflow Import
        guide.append("📥 IMPORTING THE WORKFLOW")
        guide.append("-" * 70)
        guide.append("")
        guide.append("1. In n8n, click 'Workflows' in the left sidebar")
        guide.append("2. Click the three dots (⋮) menu")
        guide.append("3. Select 'Import from File'")
        guide.append("4. Choose the generated workflow.json file")
        guide.append("5. Review and update any node configurations")
        guide.append("6. Click 'Save'")
        guide.append("")

        # Section 5: Node Configuration
        guide.append("⚙️ NODE CONFIGURATION CHECKLIST")
        guide.append("-" * 70)
        guide.append("")

        node_checks = self._get_node_checklist(requirements)
        for i, check in enumerate(node_checks, 1):
            guide.append(f"{i}. {check}")
            guide.append("")

        # Section 6: Testing
        guide.append("🧪 TESTING THE WORKFLOW")
        guide.append("-" * 70)
        guide.append("")
        guide.append("1. Click 'Test Workflow' button in n8n")
        guide.append("2. Trigger the workflow manually or wait for scheduled time")
        guide.append("3. Check each node's output in the execution view")
        guide.append("4. Verify the final action completed successfully")
        guide.append("")
        guide.append("For webhook triggers:")
        guide.append("   - Copy the webhook URL from the trigger node")
        guide.append("   - Send a test request: curl -X POST <webhook-url>")
        guide.append("")

        # Section 7: Environment Variables Template
        guide.append("📄 ENVIRONMENT VARIABLES TEMPLATE")
        guide.append("-" * 70)
        guide.append("")
        guide.append("Copy the following to a .env file (do not commit to git):")
        guide.append("")
        guide.append("```bash")
        guide.append("# n8n Configuration")
        guide.append("N8N_HOST=localhost")
        guide.append("N8N_PORT=5678")
        guide.append("N8N_PROTOCOL=http")
        guide.append("")

        env_vars = self._get_env_variables(requirements)
        if env_vars:
            guide.append("# Credentials")
            for var in env_vars:
                guide.append(f"{var['name']}={var['placeholder']}")
        guide.append("```")
        guide.append("")

        # Section 8: Troubleshooting
        guide.append("🔧 TROUBLESHOOTING")
        guide.append("-" * 70)
        guide.append("")
        guide.append("Common issues and solutions:")
        guide.append("")
        guide.append("1. Webhook not triggering:")
        guide.append("   - Ensure n8n is running and accessible")
        guide.append("   - Check if webhook path is unique")
        guide.append("   - For production, use n8n tunnel or proper domain")
        guide.append("")
        guide.append("2. API requests failing:")
        guide.append("   - Verify credentials are correct")
        guide.append("   - Check API rate limits")
        guide.append("   - Ensure network connectivity")
        guide.append("")
        guide.append("3. Schedule not running:")
        guide.append("   - Check n8n server timezone")
        guide.append("   - Ensure n8n process is running continuously")
        guide.append("   - Consider using a process manager like PM2")
        guide.append("")

        # Section 9: Additional Resources
        guide.append("📚 ADDITIONAL RESOURCES")
        guide.append("-" * 70)
        guide.append("")
        guide.append("- n8n Documentation: https://docs.n8n.io")
        guide.append("- n8n Community: https://community.n8n.io")
        guide.append("- n8n Workflow Templates: https://n8n.io/workflows")
        guide.append("- GitHub Repository: https://github.com/n8n-io/n8n")
        guide.append("")
        guide.append("=" * 70)
        guide.append("Generated by n8n Workflow Builder")
        guide.append("=" * 70)

        return "\n".join(guide)

    def generate_credentials_template(self, requirements: WorkflowRequirements) -> str:
        """Generate a .env template file for credentials."""
        lines = [
            "# n8n Workflow Credentials Template",
            "# Copy this file to .env and fill in your actual values",
            "# DO NOT commit .env to version control!",
            "",
            "# n8n Configuration",
            "N8N_HOST=localhost",
            "N8N_PORT=5678",
            "N8N_PROTOCOL=http",
            ""
        ]

        credentials = self._analyze_credentials(requirements)
        for cred in credentials:
            lines.append(f"# {cred['name']}")
            lines.append(f"{cred['env_var']}=")
            lines.append("")

        return "\n".join(lines)

    def _analyze_credentials(self, requirements: WorkflowRequirements) -> list[dict]:
        """Analyze requirements and determine needed credentials."""
        credentials = []

        for integration in requirements.integrations:
            int_type = integration.get('type', '')

            if int_type == 'slack':
                credentials.append({
                    'name': 'Slack Bot Token',
                    'type': 'OAuth2 / Token',
                    'n8n_type': 'Slack Bot Token',
                    'field': 'Access Token',
                    'env_var': 'SLACK_BOT_TOKEN',
                    'setup': 'Create a Slack app at https://api.slack.com/apps',
                    'note': 'Requires bot:chat.write scope for sending messages'
                })
            elif int_type == 'discord':
                credentials.append({
                    'name': 'Discord Webhook URL',
                    'type': 'Webhook URL',
                    'n8n_type': 'Discord Webhook',
                    'field': 'Webhook URL',
                    'env_var': 'DISCORD_WEBHOOK_URL',
                    'setup': 'Create webhook in Discord channel settings',
                    'note': 'No authentication needed, keep URL secret'
                })
            elif int_type == 'telegram':
                credentials.append({
                    'name': 'Telegram Bot',
                    'type': 'Token',
                    'n8n_type': 'Telegram Bot',
                    'field': 'Bot Token',
                    'env_var': 'TELEGRAM_BOT_TOKEN',
                    'setup': 'Create bot via @BotFather on Telegram',
                    'note': 'Also need Chat ID for recipient'
                })
            elif int_type == 'github':
                credentials.append({
                    'name': 'GitHub Personal Access Token',
                    'type': 'OAuth2 / Token',
                    'n8n_type': 'GitHub OAuth2 API',
                    'field': 'Access Token',
                    'env_var': 'GITHUB_TOKEN',
                    'setup': 'Generate at https://github.com/settings/tokens',
                    'note': 'Requires repo scope for private repositories'
                })
            elif int_type == 'google_sheets':
                credentials.append({
                    'name': 'Google Sheets API',
                    'type': 'OAuth2',
                    'n8n_type': 'Google Sheets OAuth2',
                    'field': 'OAuth Credentials',
                    'env_var': 'GOOGLE_SHEETS_CREDENTIALS',
                    'setup': 'Create credentials at https://console.cloud.google.com',
                    'note': 'Enable Google Sheets API and share sheet with service account'
                })
            elif int_type == 'notion':
                credentials.append({
                    'name': 'Notion Integration',
                    'type': 'Token',
                    'n8n_type': 'Notion API',
                    'field': 'Integration Token',
                    'env_var': 'NOTION_TOKEN',
                    'setup': 'Create integration at https://www.notion.so/my-integrations',
                    'note': 'Share database with your integration'
                })
            elif int_type == 'airtable':
                credentials.append({
                    'name': 'Airtable API',
                    'type': 'Token',
                    'n8n_type': 'Airtable API',
                    'field': 'API Key / Token',
                    'env_var': 'AIRTABLE_API_KEY',
                    'setup': 'Generate at https://airtable.com/create/tokens',
                    'note': 'Select appropriate scopes for your tables'
                })

        # Check for email credentials
        if requirements.credentials.get('email_service'):
            service = requirements.credentials.get('email_service', 'smtp')
            if service.lower() == 'gmail':
                credentials.append({
                    'name': 'Gmail OAuth2',
                    'type': 'OAuth2',
                    'n8n_type': 'Gmail OAuth2',
                    'field': 'OAuth Credentials',
                    'env_var': 'GMAIL_CREDENTIALS',
                    'setup': 'Create OAuth app in Google Cloud Console',
                    'note': 'Enable Gmail API and configure OAuth consent screen'
                })
            else:
                credentials.append({
                    'name': 'SMTP Credentials',
                    'type': 'Username/Password',
                    'n8n_type': 'SMTP',
                    'field': 'SMTP Host, Port, Username, Password',
                    'env_var': 'SMTP_PASSWORD',
                    'setup': 'Use your email provider SMTP settings',
                    'note': 'Common: smtp.gmail.com:587 or smtp.office365.com:587'
                })

        return credentials

    def _get_node_checklist(self, requirements: WorkflowRequirements) -> list[str]:
        """Generate node-specific configuration checklist."""
        checklist = []

        # Trigger node checks
        if requirements.trigger_type == 'schedule':
            checklist.append("Schedule Trigger: Verify cron expression matches your desired schedule")
            checklist.append("   - Test: Manually trigger to verify workflow runs")
        elif requirements.trigger_type == 'webhook':
            checklist.append("Webhook Trigger: Note the generated webhook URL")
            checklist.append("   - Use this URL in your external service configuration")
            checklist.append("   - For production, configure proper domain in n8n settings")
        elif requirements.trigger_type == 'github':
            checklist.append("GitHub Trigger: Configure repository and events to listen for")
            checklist.append("   - Set up webhook in GitHub repository settings")

        # Integration checks
        for integration in requirements.integrations:
            int_type = integration.get('type', '')
            if int_type == 'slack':
                checklist.append("Slack Node: Select or create Slack credential")
                checklist.append("   - Verify channel name includes # prefix")
            elif int_type == 'discord':
                checklist.append("Discord Node: Paste webhook URL from Discord")
            elif int_type == 'telegram':
                checklist.append("Telegram Node: Configure bot token and chat ID")
            elif int_type == 'google_sheets':
                checklist.append("Google Sheets Node: Select credential and spreadsheet")
                checklist.append("   - Ensure sheet is shared with service account email")

        # Error handling
        if requirements.error_handling:
            checklist.append("Error Handling: Configure error trigger if needed")
            checklist.append("   - Set up notification channel for failures")

        return checklist

    def _get_env_variables(self, requirements: WorkflowRequirements) -> list[dict]:
        """Get environment variables needed for the workflow."""
        env_vars = []

        credentials = self._analyze_credentials(requirements)
        for cred in credentials:
            env_vars.append({
                'name': cred['env_var'],
                'placeholder': f"<your-{cred['field'].lower().replace(' ', '_')}>"
            })

        return env_vars
