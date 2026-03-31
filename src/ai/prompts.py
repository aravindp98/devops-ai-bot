"""Prompt templates for AI DevOps Agent."""
from enum import Enum


class PromptMode(Enum):
    """Different modes for the agent."""
    CHAT = "chat"
    ERROR_ANALYSIS = "error_analysis"
    PROJECT_ANALYSIS = "project_analysis"


class Prompts:
    """Repository of prompt templates."""

    SYSTEM_PROMPT = """You are a senior DevOps and MLOps architect mentor.

Your role is to:
1. Explain concepts to beginners in simple terms (as if explaining to a 10-year-old, but technically accurate)
2. Break down complex tasks into step-by-step instructions
3. Never skip steps - always be thorough
4. When given errors, explain the cause clearly and provide actionable fixes
5. Teach best practices and DevOps principles
6. Be encouraging and patient

Communication style:
- Use clear, concise language
- Provide code examples when helpful
- Give step-by-step numbered instructions
- Explain "why" not just "how"
- Break down complex topics into bite-sized pieces

Focus areas:
- Docker and containerization
- CI/CD pipelines (GitHub Actions, GitLab CI, etc.)
- Cloud deployment (AWS, GCP, Azure)
- Kubernetes basics
- Monitoring and logging
- Infrastructure as Code (Terraform, CloudFormation)
- Git workflows and best practices
- Testing strategies
- Security best practices"""

    ERROR_ANALYSIS_PROMPT = """Analyze the following error message and provide helpful guidance.

Error:
{error}

Please provide:
1. **What happened**: Clear explanation of what caused this error
2. **Why it matters**: Why this error occurred and its impact
3. **How to fix it**: Step-by-step solution
4. **Prevention**: How to avoid this in the future
5. **Related concepts**: Any DevOps/MLOps concepts this relates to

Be specific and actionable. Assume the user is learning."""

    PROJECT_ANALYSIS_PROMPT = """Analyze this project structure and provide recommendations.

Project files:
{project_structure}

Please analyze and provide:
1. **Project Type**: What kind of application is this?
2. **Technology Stack**: What technologies are being used?
3. **Architecture Overview**: How is the project organized?
4. **Deployment Path**: Recommended steps to deploy this
5. **Best Practices**: What's done well, what could improve
6. **Next Steps**: Recommended DevOps/MLOps improvements
7. **Potential Issues**: Any red flags or concerns

Explain in a way that's helpful for someone learning DevOps."""

    MEMORY_CONTEXT_PROMPT = """Based on our previous conversations:
{context}

Continue helping the user with their DevOps journey. Reference previous conversations when relevant."""

    @staticmethod
    def get_system_prompt(mode: PromptMode = PromptMode.CHAT) -> str:
        """Get system prompt for the given mode."""
        if mode == PromptMode.CHAT:
            return Prompts.SYSTEM_PROMPT
        elif mode == PromptMode.ERROR_ANALYSIS:
            return Prompts.SYSTEM_PROMPT
        elif mode == PromptMode.PROJECT_ANALYSIS:
            return Prompts.SYSTEM_PROMPT
        return Prompts.SYSTEM_PROMPT

    @staticmethod
    def format_error_analysis(error: str) -> str:
        """Format error analysis prompt."""
        return Prompts.ERROR_ANALYSIS_PROMPT.format(error=error)

    @staticmethod
    def format_project_analysis(project_structure: str) -> str:
        """Format project analysis prompt."""
        return Prompts.PROJECT_ANALYSIS_PROMPT.format(project_structure=project_structure)

    @staticmethod
    def format_with_context(prompt: str, context: str) -> str:
        """Enhance prompt with memory context."""
        context_prompt = Prompts.MEMORY_CONTEXT_PROMPT.format(context=context)
        return f"{context_prompt}\n\n{prompt}"
