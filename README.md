# n8n Workflow Builder

An interactive CLI tool that automatically builds n8n workflows based on user requirements. The system asks clarifying questions to understand your needs and generates a complete n8n workflow JSON file along with setup instructions.

## Features

- 🤖 **Interactive Question Flow** - Automatically asks clarifying questions after each input
- 📦 **Open Source** - Built entirely with open-source tools and libraries
- 🔧 **n8n Native** - Generates valid n8n workflow JSON ready for import
- 📝 **Setup Documentation** - Generates a summary file with all required configurations
- 🎯 **Smart Node Detection** - Automatically suggests appropriate n8n nodes based on requirements
- 🔗 **Connection Handling** - Properly connects nodes with correct input/output relationships

## Installation

```bash
git clone https://github.com/nevinnnnnnn/n8n-workflow-builder.git
cd n8n-workflow-builder
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Follow the interactive prompts to describe your workflow requirements. The system will:

1. Ask about your workflow goals
2. Clarify triggers, actions, and integrations
3. Request credentials and setup information
4. Generate the workflow JSON
5. Create a setup summary file

## Example Session

```
$ python main.py

🔧 n8n Workflow Builder
======================

Describe what you want your workflow to do:
> Send me a daily email with weather forecast

📋 Clarifying Questions:
  1. What email service do you use? (Gmail, Outlook, SMTP)
  2. What location for weather?
  3. What time should the email be sent?
  ...

✅ Workflow generated: weather_email_workflow.json
📄 Setup guide: setup_instructions.txt
```

## Output Files

- `workflow.json` - The n8n workflow file ready for import
- `setup_instructions.txt` - Detailed setup requirements and configurations
- `credentials_template.env` - Environment variables template for credentials

## Supported Nodes

- **Triggers**: Schedule, Webhook, Manual
- **Actions**: HTTP Request, Email (SMTP/Gmail), Code/Function
- **Integrations**: Slack, Discord, Telegram, GitHub, Notion, Airtable
- **Logic**: IF/Switch, Merge, Split In Batches
- **Data**: Set, Transform, Aggregate

## Self-Hosted n8n Setup

For complete self-hosted setup with Docker:

```bash
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n
```

## License

MIT License
