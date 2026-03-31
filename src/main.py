"""CLI interface for AI DevOps Agent."""
import sys
import io
# Force UTF-8 encoding for stdout and stderr
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import click
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from pathlib import Path
from typing import Optional

from src.config import get_config, load_config
from src.utils.logger import get_logger
from src.memory.store import get_memory
from src.ai.client import get_nvidia_client, NvidiaAPIError
from src.ai.response_handler import ResponseHandler
from src.analyzers.error_analyzer import ErrorAnalyzer
from src.analyzers.project_analyzer import ProjectAnalyzer
from src.knowledge_base import get_knowledge_base
from src.educational_prompts import EducationalPrompts
from src.learning_paths import get_learning_engine
from src.error_resolver import get_error_resolver

# Setup - Create console with UTF-8 encoding
logger = get_logger(__name__)
console = Console(force_terminal=True, legacy_windows=False)


class DevOpsAgent:
    """Main agent class that orchestrates everything."""

    def __init__(self):
        """Initialize the agent."""
        self.config = get_config()
        self.memory = get_memory()
        self.ai_client = get_nvidia_client()
        self.error_analyzer = ErrorAnalyzer()
        self.project_analyzer = ProjectAnalyzer()
        self.response_handler = ResponseHandler()

    def print_header(self):
        """Print welcome header."""
        header = Panel(
            "[bold cyan]🚀 AI DevOps Mentor Agent[/bold cyan]\n"
            "[yellow]Your personal AI guide for DevOps & MLOps[/yellow]",
            border_style="cyan",
        )
        console.print(header)

    def print_error(self, message: str):
        """Print error message."""
        console.print(f"[bold red]❌ Error:[/bold red] {message}")

    def print_success(self, message: str):
        """Print success message."""
        console.print(f"[bold green]✓[/bold green] {message}")

    def print_info(self, message: str):
        """Print info message."""
        console.print(f"[bold blue]ℹ[/bold blue] {message}")

    def print_ai_response(self, response: str):
        """Print AI response with formatting."""
        formatted = self.response_handler.format_for_display(response)
        console.print("\n[bold cyan]🤖 AI Mentor:[/bold cyan]")
        console.print(formatted)
        console.print()


@click.group()
def cli():
    """AI DevOps Mentor Agent - Learn DevOps with AI guidance."""
    pass


@cli.command()
def chat():
    """Interactive conversation with the AI mentor."""
    agent =  DevOpsAgent()

    try:
        agent.ai_client.test_connection()
    except NvidiaAPIError as e:
        agent.print_error(f"Cannot connect to NVIDIA API: {e}")
        raise click.Exit(1)

    agent.print_header()
    console.print("[dim]Type 'help' for commands, 'quit' to exit[/dim]\n")

    while True:
        try:
            user_input = console.input("[bold]You:[/bold] ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["quit", "exit", "q"]:
                agent.print_info("Goodbye! Keep learning! 👋")
                break

            if user_input.lower() == "help":
                console.print("""
[bold cyan]Available Commands:[/bold cyan]
  /error <error_message>    - Analyze an error
  /analyze <path>           - Analyze a project
  /memory                   - View conversation history
  /clear                    - Clear memory
  help                      - Show this help
  quit                      - Exit the agent
                """)
                continue

            # Check for special commands
            if user_input.startswith("/error"):
                error_msg = user_input.replace("/error", "").strip()
                if not error_msg:
                    agent.print_error("Please provide an error message")
                    continue
                _handle_error_analysis(agent, error_msg)
                continue

            if user_input.startswith("/analyze"):
                project_path = user_input.replace("/analyze", "").strip()
                if not project_path:
                    project_path = "."
                _handle_project_analysis(agent, project_path)
                continue

            if user_input == "/memory":
                _handle_show_memory(agent)
                continue

            if user_input == "/clear":
                if console.input("[yellow]Clear all memory? (yes/no):[/yellow] ").lower() == "yes":
                    agent.memory.clear_all()
                    agent.print_success("Memory cleared")
                continue

            # Regular chat
            _handle_chat(agent, user_input)

        except KeyboardInterrupt:
            agent.print_info("\nGoodbye! 👋")
            break
        except Exception as e:
            agent.print_error(f"Unexpected error: {e}")
            logger.exception("Unhandled exception in chat loop")


@cli.command()
@click.argument("error_message", required=True)
def analyze_error(error_message: str):
    """Analyze an error message."""
    agent = DevOpsAgent()
    _handle_error_analysis(agent, error_message)


@cli.command()
@click.argument("project_path", default=".", required=False)
def analyze_repo(project_path: str):
    """Analyze a project repository."""
    agent = DevOpsAgent()
    _handle_project_analysis(agent, project_path)


@cli.command()
def show_memory():
    """Display conversation history and saved items."""
    agent = DevOpsAgent()
    _handle_show_memory(agent)


@cli.command()
def clear_memory():
    """Clear all conversation memory."""
    agent = DevOpsAgent()
    if console.input("[yellow]Clear all memory? (yes/no):[/yellow] ").lower() == "yes":
        agent.memory.clear_all()
        agent.print_success("Memory cleared")


@cli.command()
def config():
    """View current configuration."""
    agent = DevOpsAgent()
    cfg = agent.config

    console.print("[bold cyan]Configuration:[/bold cyan]")
    console.print(f"Environment: [yellow]{cfg.environment}[/yellow]")
    console.print(f"Team: [yellow]{cfg.team_name}[/yellow]")
    console.print(f"Model: [yellow]{cfg.nvidia_model}[/yellow]")
    console.print(f"Max Tokens: [yellow]{cfg.max_tokens}[/yellow]")
    console.print(f"Temperature: [yellow]{cfg.temperature}[/yellow]")
    console.print(f"Log Level: [yellow]{cfg.log_level}[/yellow]")
    console.print(f"Memory Dir: [yellow]{cfg.memory_dir}[/yellow]")


@cli.command()
@click.argument("topic", required=True)
def learn(topic: str):
    """Learn a DevOps concept step-by-step."""
    agent = DevOpsAgent()
    _handle_learning_path(agent, topic)


@cli.command()
@click.argument("concept", required=True)
def explain(concept: str):
    """Get a detailed explanation of a concept (like explaining to a 10-year-old)."""
    agent = DevOpsAgent()
    _handle_concept_explanation(agent, concept)


@cli.command()
@click.argument("error_message", required=True)
def debug(error_message: str):
    """Debug an error with step-by-step guidance."""
    agent = DevOpsAgent()
    _handle_error_debugging(agent, error_message)


@cli.command()
def knowledge():
    """Show all available learning topics and documentation."""
    agent = DevOpsAgent()
    _handle_show_knowledge(agent)


@cli.command()
def test_api():
    """Test NVIDIA API connection."""
    agent = DevOpsAgent()
    try:
        agent.ai_client.test_connection()
        agent.print_success("NVIDIA API connection successful!")
    except NvidiaAPIError as e:
        agent.print_error(f"API connection failed: {e}")
        raise click.Exit(1)


# Helper functions

def _handle_chat(agent: DevOpsAgent, user_input: str):
    """Handle regular chat interaction."""
    try:
        # Add context from memory
        context = agent.memory.get_context(limit=3)
        system_prompt = agent.ai_client.model  # Will use configured system prompt

        from src.ai.prompts import Prompts, PromptMode

        messages = [
            {
                "role": "system",
                "content": Prompts.get_system_prompt(PromptMode.CHAT)
            },
            {
                "role": "user",
                "content": f"{user_input}\n\n{context}" if context != "No previous conversations." else user_input
            }
        ]

        console.print("[dim]Waiting for AI response... (this may take 30-60s)[/dim]")
        response = agent.ai_client.chat_completion(messages)
        agent.print_ai_response(response)

        # Store in memory
        agent.memory.add_conversation(user_input, response, mode="chat")

    except NvidiaAPIError as e:
        agent.print_error(f"API error: {e}")


def _handle_error_analysis(agent: DevOpsAgent, error_message: str):
    """Handle error analysis."""
    try:
        console.print("[dim]Analyzing error...[/dim]")
        result = agent.error_analyzer.analyze(error_message)

        if result["success"]:
            agent.print_ai_response(result["analysis"])
            agent.print_info(f"Error type: {result['error_type']}")
        else:
            agent.print_error(f"Analysis failed: {result['error']}")

    except Exception as e:
        agent.print_error(f"Failed to analyze error: {e}")
        logger.exception("Error during error analysis")


def _handle_project_analysis(agent: DevOpsAgent, project_path: str):
    """Handle project analysis."""
    try:
        path = Path(project_path)
        if not path.exists():
            agent.print_error(f"Project path does not exist: {project_path}")
            return

        console.print(f"[dim]Analyzing project at {project_path}...[/dim]")
        result = agent.project_analyzer.analyze(str(path))

        if result["success"]:
            agent.print_ai_response(result["analysis"])

            # Show tech stack
            if result.get("tech_stack"):
                tech_list = ", ".join(result["tech_stack"].keys())
                agent.print_info(f"Detected technologies: {tech_list}")

            # Show deployment suggestions
            suggestions = agent.project_analyzer.get_deployment_suggestions(
                list(result.get("tech_stack", {}).keys())
            )
            agent.print_info(f"Suggested deployment methods: {', '.join(suggestions)}")
        else:
            agent.print_error(f"Analysis failed: {result['error']}")

    except Exception as e:
        agent.print_error(f"Failed to analyze project: {e}")
        logger.exception("Error during project analysis")


def _handle_show_memory(agent: DevOpsAgent):
    """Show memory contents."""
    conversations = agent.memory.get_conversations(limit=10)

    if not conversations:
        agent.print_info("No conversation history found")
        return

    console.print("[bold cyan]Recent Conversations:[/bold cyan]")
    for i, conv in enumerate(conversations, 1):
        timestamp = conv.get("timestamp", "")[:10]
        mode = conv.get("mode", "chat")
        user_msg = conv.get("user_message", "")[:80]

        mode_emoji = {
            "chat": "💬",
            "error_analysis": "🐛",
            "project_analysis": "📊",
        }.get(mode, "•")

        console.print(f"{i}. [{timestamp}] {mode_emoji} {mode}: {user_msg}...")


def _handle_learning_path(agent: DevOpsAgent, topic: str):
    """Handle step-by-step learning path."""
    try:
        learning_engine = get_learning_engine()
        kb = get_knowledge_base()

        # Get learning path
        path = learning_engine.get_path(f"{topic.lower()}-beginner")
        if not path:
            agent.print_error(f"No learning path found for: {topic}")
            console.print("\nAvailable topics:")
            for path_id in learning_engine.paths:
                print(f"  - {path_id}")
            return

        # Start path
        user_id = "user_default"  # In real app, use actual user ID
        lesson = learning_engine.start_path(user_id, path.id)

        if not lesson:
            agent.print_error("Could not start learning path")
            return

        # Show lesson
        console.print(Panel(f"[bold cyan]{lesson.title}[/bold cyan]\n{lesson.description}", border_style="cyan"))
        console.print(f"\n[bold]Difficulty:[/bold] {lesson.difficulty.value}")
        console.print(f"[bold]Estimated time:[/bold] {lesson.estimated_time}")
        console.print(f"\n[bold cyan]Content:[/bold cyan]\n{lesson.content}")

        # Show example
        if lesson.working_example:
            console.print(f"\n[bold cyan]Working Example:[/bold cyan]")
            console.print(f"[dim]{lesson.working_example}[/dim]")

        # Show practice tasks
        if lesson.practice_tasks:
            console.print(f"\n[bold cyan]Practice Tasks:[/bold cyan]")
            for i, task in enumerate(lesson.practice_tasks, 1):
                console.print(f"{i}. {task}")

        # Ask if ready for next
        console.print(f"\n[bold]Did you understand this part?[/bold]")
        answer = console.input("[yellow](yes/no/explain more):[/yellow] ").lower().strip()

        if answer == "yes":
            next_lesson = learning_engine.complete_lesson(user_id, lesson.id)
            if next_lesson:
                console.print(f"[bold green]Great! Ready for next lesson?[/bold green]")
                if console.input("(yes/no):[yellow] ").lower() == "yes":
                    _handle_learning_path(agent, topic)
            else:
                agent.print_success(f"Completed {path.title}! Great job!")
        else:
            # Request more explanation
            agent.print_info("Let me explain this in a different way...")
            # Call AI for more detailed explanation
            prompt = f"""The student is learning about {lesson.title} but doesn't understand yet.

{lesson.content}

Please explain this more simply using analogies and real examples. Make it even simpler than above!"""
            _query_ai(agent, prompt)

    except Exception as e:
        agent.print_error(f"Error in learning path: {e}")
        logger.exception("Learning path error")


def _handle_concept_explanation(agent: DevOpsAgent, concept: str):
    """Handle concept explanation in simple terms."""
    try:
        kb = get_knowledge_base()
        docs = kb.search_by_category(concept.lower())

        if not docs:
            docs = kb.get_beginner_docs()

        prompt = f"""Explain '{concept}' like you're talking to a 10-year-old:

1. **Simple Analogy** - Compare to something they know
2. **Why It Matters** - What problem does it solve?
3. **Real Example** - Give a concrete example
4. **Key Points** - What's most important to remember?
5. **Next Step** - What should they learn next?

Be encouraging! Make it fun and easy to understand."""

        console.print("[dim]Generating explanation...[/dim]")
        _query_ai(agent, prompt)

        # Store in memory
        agent.memory.add_conversation(
            user_message=f"Explain: {concept}",
            ai_response="[Explanation stored]",
            mode="learning",
            metadata={"concept": concept, "type": "explanation"}
        )

    except Exception as e:
        agent.print_error(f"Error explaining concept: {e}")


def _handle_error_debugging(agent: DevOpsAgent, error_message: str):
    """Handle detailed error debugging with step-by-step guidance."""
    try:
        error_resolver = get_error_resolver()

        # Try to find matching error pattern
        result = error_resolver.find_error_solution(error_message)

        if result:
            pattern, solution = result
            console.print(Panel(f"[bold cyan]{solution.title}[/bold cyan]", border_style="red"))

            # Explanation
            console.print(f"\n[bold yellow]What Happened:[/bold yellow]")
            console.print(solution.explanation)

            # Root causes
            console.print(f"\n[bold yellow]Possible Causes:[/bold yellow]")
            for i, cause in enumerate(solution.root_causes, 1):
                console.print(f"{i}. {cause}")

            # Solutions
            console.print(f"\n[bold yellow]How to Fix It (Try in Order):[/bold yellow]")
            for i, sol in enumerate(solution.solutions, 1):
                console.print(f"\n{sol}")

            # Verification
            console.print(f"\n[bold yellow]How to Verify It Worked:[/bold yellow]")
            console.print(solution.verification)

            # Prevention
            console.print(f"\n[bold cyan]How to Prevent This Next Time:[/bold cyan]")
            console.print(solution.prevention)

            # Related learning
            if solution.related_concepts:
                console.print(f"\n[bold cyan]Learn More About:[/bold cyan]")
                for concept in solution.related_concepts:
                    console.print(f"  - {concept}")

            # Source
            console.print(f"\n[bold dim]Official Source: {solution.official_source}[/bold dim]")

            # Store in memory
            agent.memory.add_error(
                error_message=error_message,
                error_type=pattern.common_name,
                explanation=solution.explanation,
                solution=solution.solutions[0] if solution.solutions else None
            )
        else:
            console.print("[yellow]Error pattern not found in database.[/yellow]")
            console.print("[dim]Let me ask the AI for help...[/dim]")

            prompt = f"""A student got this error and is stuck:

ERROR: {error_message}

Please help them debug it step-by-step:
1. **What does this error mean?** (explain simply)
2. **Why did it happen?** (root cause)
3. **How to fix it?** (exact steps)
4. **How to verify?** (test the fix)
5. **How to prevent?** (best practice)

Be a patient teacher!"""

            _query_ai(agent, prompt)

    except Exception as e:
        agent.print_error(f"Error during debugging: {e}")
        logger.exception("Debugging error")


def _handle_show_knowledge(agent: DevOpsAgent):
    """Show all available knowledge and learning topics."""
    kb = get_knowledge_base()
    learning_engine = get_learning_engine()

    console.print(Panel("[bold cyan]Available Learning Topics & Official Documentation[/bold cyan]", border_style="cyan"))

    # Show learning paths
    console.print("\n[bold cyan]Learning Paths:[/bold cyan]")
    for path_id, path in learning_engine.paths.items():
        console.print(f"\n  [bold yellow]{path.id.upper()}[/bold yellow]")
        console.print(f"  {path.description}")
        console.print(f"  Time: {path.estimated_total_time} | Level: {path.target_level.value}")
        console.print(f"  Lessons: {len(path.lessons)}")

    # Show beginner documents
    console.print("\n[bold cyan]Beginner Topics:[/bold cyan]")
    for doc in kb.get_beginner_docs():
        console.print(f"\n  [bold yellow]{doc.title}[/bold yellow]")
        console.print(f"  {doc.summary}")
        console.print(f"  Concepts: {', '.join(doc.key_concepts[:2])}")
        console.print(f"  Source: {doc.source.value}")

    # Show commands
    console.print("\n[bold cyan]Commands to Use:[/bold cyan]")
    console.print("  learn <topic>     - Start step-by-step learning")
    console.print("  explain <concept> - Get simple explanation")
    console.print("  debug <error>     - Get help debugging errors")
    console.print("  chat              - Talk to AI mentor")


def _query_ai(agent: DevOpsAgent, prompt: str):
    """Query AI directly and display response."""
    try:
        from src.ai.prompts import Prompts, PromptMode

        messages = [
            {
                "role": "system",
                "content": EducationalPrompts.SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": prompt
            }
        ]

        console.print("[dim]Thinking... (may take 30-60 seconds)[/dim]")
        response = agent.ai_client.chat_completion(messages)
        agent.print_ai_response(response)

    except NvidiaAPIError as e:
        agent.print_error(f"API error: {e}")
    except Exception as e:
        agent.print_error(f"Error querying AI: {e}")


if __name__ == "__main__":
    cli()
