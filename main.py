#!/usr/bin/env python3
"""
n8n Workflow Builder - Interactive CLI

An interactive tool that builds n8n workflows based on user requirements
by asking clarifying questions and generating complete workflow JSON files.
"""

import sys
import os
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.markdown import Markdown
from rich.table import Table

from n8n_builder import (
    WorkflowGenerator,
    QuestionEngine,
    NodeTemplates,
    SetupGenerator
)


console = Console()


def print_banner():
    """Print the application banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🤖 n8n Workflow Builder                                 ║
║   Automated workflow generation from natural language     ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
"""
    console.print(Panel(banner, style="blue"))


def print_status(message: str, emoji: str = "📋"):
    """Print a status message."""
    console.print(f"{emoji} {message}")


def collect_requirements(question_engine: QuestionEngine) -> bool:
    """
    Interactive loop to collect requirements from user.

    Returns True when ready to generate, False if user wants to quit.
    """
    # Initial question
    console.print()
    user_input = Prompt.ask(question_engine.ask_initial_question())

    if user_input.lower() in ['quit', 'exit', 'q']:
        return False

    question_engine.requirements.description = user_input

    # Generate clarifying questions
    max_iterations = 10
    iteration = 0

    while iteration < max_iterations:
        iteration += 1

        # Generate questions based on input
        questions = question_engine.generate_clarifying_questions(user_input)

        # Check if we should generate
        generate_question = next(
            (q for q in questions if 'generate' in q.lower()),
            None
        )

        if generate_question:
            console.print()
            if Confirm.ask("✅ Generate workflow now?", default=True):
                return True
            else:
                # Ask for more details
                more_input = Prompt.ask("What else would you like to add?")
                if more_input.lower() in ['quit', 'exit', 'q', 'no', 'n']:
                    return True
                question_engine.question_history.append(more_input)
                continue

        # Ask clarifying questions
        console.print()
        console.print(Panel(
            "📋 Clarifying Questions",
            style="yellow"
        ))

        for question in questions[:3]:  # Ask up to 3 questions at a time
            console.print()
            answer = Prompt.ask(f"  {question}")

            if answer.lower() in ['quit', 'exit', 'q']:
                return False

            question_engine.update_requirements(question, answer)

        # Check if user wants to continue
        console.print()
        if not Confirm.ask("📝 Add more details or refine requirements?", default=True):
            return True

        # Get additional input
        additional = Prompt.ask("What would you like to add or change?")
        if additional.lower() in ['quit', 'exit', 'q', 'nothing', 'no']:
            return True

        user_input = additional
        question_engine.question_history.append(additional)

    return True


def display_workflow_summary(requirements, workflow):
    """Display a summary of the generated workflow."""
    console.print()
    console.print(Panel(
        "✅ Workflow Generated Successfully!",
        style="green"
    ))

    # Create summary table
    table = Table(title="Workflow Summary", show_header=True)
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="white")

    table.add_row("Name", workflow.get('name', 'N/A'))
    table.add_row("Trigger Type", requirements.trigger_type or "Manual")
    table.add_row("Nodes", str(len(workflow.get('nodes', []))))
    table.add_row("Actions", str(len(requirements.actions)))
    table.add_row("Integrations", str(len(requirements.integrations)))

    console.print(table)


def save_outputs(workflow, setup_guide, credentials_template, output_dir: str = "."):
    """Save all generated files."""
    output_path = Path(output_dir)

    # Sanitize workflow name for filename
    workflow_name = workflow.get('name', 'workflow').lower()
    workflow_name = ''.join(c if c.isalnum() or c in ' -_' else '' for c in workflow_name)
    workflow_name = workflow_name.replace(' ', '_')

    # Save workflow JSON
    workflow_file = output_path / f"{workflow_name}_workflow.json"
    with open(workflow_file, 'w') as f:
        import json
        json.dump(workflow, f, indent=2)
    console.print(f"💾 Workflow saved: [green]{workflow_file}[/green]")

    # Save setup guide
    setup_file = output_path / "setup_instructions.txt"
    with open(setup_file, 'w') as f:
        f.write(setup_guide)
    console.print(f"📄 Setup guide saved: [green]{setup_file}[/green]")

    # Save credentials template
    creds_file = output_path / "credentials_template.env"
    with open(creds_file, 'w') as f:
        f.write(credentials_template)
    console.print(f"🔐 Credentials template saved: [green]{creds_file}[/green]")

    return workflow_file, setup_file, creds_file


def main():
    """Main entry point."""
    print_banner()

    # Initialize components
    question_engine = QuestionEngine()
    workflow_generator = WorkflowGenerator()
    setup_generator = SetupGenerator()

    try:
        # Collect requirements interactively
        should_generate = collect_requirements(question_engine)

        if not should_generate:
            console.print()
            console.print("[yellow]Workflow generation cancelled.[/yellow]")
            sys.exit(0)

        # Get requirements
        requirements = question_engine.get_requirements()

        # Generate workflow
        console.print()
        console.print("⚙️  Generating workflow...")

        workflow = workflow_generator.generate(requirements)

        # Generate setup guide
        setup_guide = setup_generator.generate_setup_guide(
            requirements,
            workflow.get('name', 'Workflow')
        )

        # Generate credentials template
        credentials_template = setup_generator.generate_credentials_template(requirements)

        # Display summary
        display_workflow_summary(requirements, workflow)

        # Save outputs
        print_status("Saving generated files...", "💾")
        workflow_file, setup_file, creds_file = save_outputs(
            workflow,
            setup_guide,
            credentials_template
        )

        # Final instructions
        console.print()
        console.print(Panel(
            Markdown(f"""
## Next Steps

1. **Review the workflow file**: `{workflow_file}`
2. **Set up credentials**: Follow instructions in `{setup_file}`
3. **Import to n8n**:
   - Open n8n (http://localhost:5678)
   - Go to Workflows → Import from File
   - Select `{workflow_file}`
4. **Configure credentials** in each node
5. **Test the workflow** using the Test button

## Quick Start n8n

```bash
docker run -it --rm -p 5678:5678 -v ~/.n8n:/home/node/.n8n n8nio/n8n
```
"""),
            title="🚀 Next Steps",
            style="green"
        ))

        console.print()
        console.print("[bold green]✨ Workflow generation complete![/bold green]")

    except KeyboardInterrupt:
        console.print()
        console.print("[yellow]Operation cancelled by user.[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print()
        console.print(f"[bold red]Error: {e}[/bold red]")
        console.print("[yellow]Please try again or report this issue.[/yellow]")
        sys.exit(1)


if __name__ == "__main__":
    main()
