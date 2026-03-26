"""Question engine for gathering workflow requirements."""

from typing import Optional
from dataclasses import dataclass, field


@dataclass
class WorkflowRequirements:
    """Stores gathered workflow requirements."""
    description: str = ""
    trigger_type: str = ""
    trigger_details: dict = field(default_factory=dict)
    actions: list[dict] = field(default_factory=list)
    integrations: list[dict] = field(default_factory=list)
    credentials: dict = field(default_factory=dict)
    schedule: str = ""
    conditions: list[dict] = field(default_factory=list)
    error_handling: bool = False
    notifications: list[dict] = field(default_factory=list)


class QuestionEngine:
    """Handles interactive questioning to gather workflow requirements."""

    def __init__(self):
        self.requirements = WorkflowRequirements()
        self.question_history: list[str] = []

    def ask_initial_question(self) -> str:
        """Return the initial question to start the conversation."""
        return """
🔧 n8n Workflow Builder
======================

Describe what you want your workflow to do in natural language.
Examples:
  • "Send me a daily weather forecast email"
  • "When a new GitHub issue is created, post to Slack"
  • "Scrape a website every hour and save to Google Sheets"
  • "Process form submissions and send to CRM"

Your workflow idea: """

    def generate_clarifying_questions(self, user_input: str) -> list[str]:
        """Generate clarifying questions based on user input."""
        questions = []
        user_input_lower = user_input.lower()

        self.question_history.append(user_input)

        # Detect trigger type
        if any(word in user_input_lower for word in ['daily', 'every', 'hour', 'minute', 'schedule', 'cron']):
            self.requirements.trigger_type = "schedule"
            questions.append("📅 What schedule do you want? (e.g., 'every day at 9am', 'every 30 minutes', '0 9 * * *')")
        elif any(word in user_input_lower for word in ['webhook', 'api', 'endpoint', 'post to']):
            self.requirements.trigger_type = "webhook"
            questions.append("🔗 What HTTP method should the webhook accept? (GET/POST)")
        elif any(word in user_input_lower for word in ['github', 'issue', 'pr', 'commit', 'star']):
            self.requirements.trigger_type = "github"
            questions.append("📂 Which GitHub repository should this monitor? (owner/repo)")
        elif any(word in user_input_lower for word in ['form', 'submission', 'typeform']):
            self.requirements.trigger_type = "webhook"
        else:
            questions.append("❓ What should trigger this workflow? (schedule/webhook/manual/github)")

        # Detect email actions
        if any(word in user_input_lower for word in ['email', 'mail', 'send me', 'notify me']):
            questions.append("📧 What email service do you use? (gmail/smtp/outlook)")
            if 'to' not in user_input_lower or '@' not in user_input:
                questions.append("📬 What email address should receive the notification?")
            if 'subject' not in user_input_lower:
                questions.append("📝 What should the email subject be?")

        # Detect Slack
        if any(word in user_input_lower for word in ['slack', 'channel']):
            questions.append("💬 Which Slack channel should messages go to?")
            questions.append("🔗 Do you have a Slack bot token? (xoxb-...)")

        # Detect Discord
        if any(word in user_input_lower for word in ['discord']):
            questions.append("🎮 Do you have a Discord webhook URL?")

        # Detect Telegram
        if any(word in user_input_lower for word in ['telegram']):
            questions.append("📱 What's your Telegram chat ID?")
            questions.append("🤖 Do you have a Telegram bot token?")

        # Detect HTTP requests/APIs
        if any(word in user_input_lower for word in ['api', 'http', 'request', 'fetch', 'get from', 'scrape']):
            questions.append("🌐 What's the API endpoint URL?")
            if any(word in user_input_lower for word in ['post', 'send', 'submit']):
                questions.append("📤 Should this be a POST request? (or GET)")

        # Detect scheduling details
        if self.requirements.trigger_type == "schedule" or 'schedule' in user_input_lower:
            if not self.requirements.schedule:
                questions.append("⏰ What time should this run? (e.g., '9am daily', 'every 30 minutes')")

        # Detect data storage
        if any(word in user_input_lower for word in ['sheet', 'spreadsheet', 'google sheet', 'airtable', 'database', 'notion']):
            if 'google sheet' in user_input_lower or 'spreadsheet' in user_input_lower:
                questions.append("📊 What's the Google Sheet ID or name?")
            if 'notion' in user_input_lower:
                questions.append("📓 What's the Notion database ID?")
            if 'airtable' in user_input_lower:
                questions.append("🗃️ What's the Airtable base ID and table name?")

        # Detect conditions
        if any(word in user_input_lower for word in ['if', 'when', 'only if', 'condition', 'check']):
            questions.append("🔀 What condition should be checked? (describe the logic)")

        # Detect error handling
        if any(word in user_input_lower for word in ['error', 'fail', 'retry', 'alert if']):
            self.requirements.error_handling = True
            questions.append("⚠️ How should errors be handled? (email notification, Slack alert, retry)")

        # Detect authentication needs
        if any(word in user_input_lower for word in ['auth', 'token', 'api key', 'credential', 'password']):
            questions.append("🔐 What credentials are needed? (API keys, tokens, etc.)")

        # Check if we have enough info to proceed
        if len(questions) == 0:
            questions.append("✅ I have enough information. Should I generate the workflow now? (yes/no)")

        return questions

    def update_requirements(self, question: str, answer: str):
        """Update requirements based on user answer."""
        question_lower = question.lower()

        # Schedule handling
        if 'schedule' in question_lower or 'time' in question_lower or 'cron' in question_lower:
            self.requirements.schedule = answer
            # Convert natural language to cron
            self.requirements.trigger_details['cron'] = self._parse_schedule(answer)

        # Email handling
        if 'email service' in question_lower:
            self.requirements.credentials['email_service'] = answer
        if 'email address' in question_lower or 'receive' in question_lower:
            self.requirements.credentials['email_to'] = answer
        if 'subject' in question_lower:
            self.requirements.credentials['email_subject'] = answer

        # Slack handling
        if 'slack channel' in question_lower:
            self.requirements.integrations.append({'type': 'slack', 'channel': answer})
        if 'slack token' in question_lower or 'bot token' in question_lower:
            self.requirements.credentials['slack_token'] = answer

        # Discord handling
        if 'discord webhook' in question_lower:
            self.requirements.integrations.append({'type': 'discord', 'webhook_url': answer})

        # Telegram handling
        if 'chat id' in question_lower:
            self.requirements.credentials['telegram_chat_id'] = answer
        if 'bot token' in question_lower and 'telegram' in question_lower:
            self.requirements.credentials['telegram_token'] = answer

        # API/HTTP handling
        if 'endpoint' in question_lower or 'url' in question_lower:
            self.requirements.actions.append({'type': 'http', 'url': answer})
        if 'method' in question_lower or 'http method' in question_lower:
            if self.requirements.actions:
                self.requirements.actions[-1]['method'] = answer.upper()

        # GitHub handling
        if 'repository' in question_lower:
            self.requirements.integrations.append({'type': 'github', 'repository': answer})

        # Google Sheets/Notion/Airtable
        if 'sheet' in question_lower or 'spreadsheet' in question_lower:
            self.requirements.integrations.append({'type': 'google_sheets', 'sheet_id': answer})
        if 'notion' in question_lower and 'database' in question_lower:
            self.requirements.integrations.append({'type': 'notion', 'database_id': answer})
        if 'airtable' in question_lower:
            self.requirements.integrations.append({'type': 'airtable', 'config': answer})

        # Condition handling
        if 'condition' in question_lower or 'logic' in question_lower:
            self.requirements.conditions.append({'description': answer})

        # Error handling
        if 'error' in question_lower or 'handled' in question_lower:
            self.requirements.notifications.append({'type': 'error', 'method': answer})

        # Generate confirmation
        if 'generate' in question_lower or 'now' in question_lower:
            pass  # Ready to generate

    def _parse_schedule(self, schedule: str) -> str:
        """Convert natural language schedule to cron expression."""
        schedule_lower = schedule.lower()

        # Common patterns
        if 'midnight' in schedule_lower or '12 am' in schedule_lower:
            return "0 0 * * *"
        elif 'noon' in schedule_lower or '12 pm' in schedule_lower:
            return "0 12 * * *"
        elif 'every minute' in schedule_lower:
            return "* * * * *"
        elif 'every 5 minute' in schedule_lower or '5 minute' in schedule_lower:
            return "*/5 * * * *"
        elif 'every 10 minute' in schedule_lower or '10 minute' in schedule_lower:
            return "*/10 * * * *"
        elif 'every 15 minute' in schedule_lower or '15 minute' in schedule_lower:
            return "*/15 * * * *"
        elif 'every 30 minute' in schedule_lower or '30 minute' in schedule_lower:
            return "*/30 * * * *"
        elif 'hourly' in schedule_lower or 'every hour' in schedule_lower:
            return "0 * * * *"
        elif 'daily' in schedule_lower or 'every day' in schedule_lower:
            # Extract time if specified
            for hour in ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']:
                if f'{hour}am' in schedule_lower:
                    return f"0 {hour} * * *"
                elif f'{hour}pm' in schedule_lower:
                    return f"0 {int(hour) + 12} * * *"
            return "0 9 * * *"  # Default 9am
        elif 'weekly' in schedule_lower or 'every week' in schedule_lower:
            return "0 9 * * 1"  # Monday at 9am
        elif 'monthly' in schedule_lower or 'every month' in schedule_lower:
            return "0 9 1 * *"  # 1st of month at 9am

        # Try to extract time from strings like "9am", "2:30pm", etc.
        import re
        time_match = re.search(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?', schedule_lower)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2)) if time_match.group(2) else 0
            if time_match.group(3) == 'pm' and hour != 12:
                hour += 12
            elif time_match.group(3) == 'am' and hour == 12:
                hour = 0
            return f"{minute} {hour} * * *"

        return "0 9 * * *"  # Default

    def get_requirements(self) -> WorkflowRequirements:
        """Return collected requirements."""
        return self.requirements

    def is_ready_to_generate(self) -> bool:
        """Check if we have enough information to generate workflow."""
        # Need at least a trigger type
        if not self.requirements.trigger_type:
            return False
        return True
