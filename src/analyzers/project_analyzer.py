"""Project structure analysis and recommendations."""
from pathlib import Path
from typing import Dict, Any, Optional, List
from src.ai.client import get_nvidia_client, NvidiaAPIError
from src.ai.prompts import Prompts, PromptMode
from src.memory.store import get_memory
from src.tools.file_reader import FileReaderTool
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ProjectAnalyzer:
    """Analyzes project structure and provides recommendations."""

    def __init__(self):
        """Initialize project analyzer."""
        self.client = get_nvidia_client()
        self.memory = get_memory()
        self.file_reader = FileReaderTool()

        # Tech stack patterns
        self.tech_patterns = {
            "python": [".py", "requirements.txt", "setup.py", "pyproject.toml"],
            "nodejs": ["package.json", "package-lock.json", "yarn.lock", ".js", ".ts"],
            "java": [".java", "pom.xml", "build.gradle"],
            "go": [".go", "go.mod", "go.sum"],
            "rust": [".rs", "Cargo.toml"],
            "docker": ["Dockerfile", "docker-compose.yml"],
            "kubernetes": ["k8s/", "helm/", "deployment.yaml"],
            "ci_cd": [".github/", ".gitlab-ci.yml", "Jenkinsfile"],
        }

    def detect_tech_stack(self, project_path: str) -> Dict[str, List[str]]:
        """
        Detect technologies used in project.

        Args:
            project_path: Path to project root

        Returns:
            Dict of detected technologies
        """
        project_dir = Path(project_path)
        detected = {}

        try:
            # Get all files in project (recursive)
            all_files = []
            all_files.extend(p.name for p in project_dir.rglob("*") if p.is_file())

            for tech, patterns in self.tech_patterns.items():
                matches = [f for f in all_files if any(p in f for p in patterns)]
                if matches:
                    detected[tech] = matches[:3]  # Show first 3 matches

            return detected

        except Exception as e:
            logger.error(f"Error detecting tech stack: {e}")
            return {}

    def get_project_structure(self, project_path: str) -> str:
        """
        Get readable project structure.

        Args:
            project_path: Path to project

        Returns:
            Text representation of structure
        """
        try:
            result = self.file_reader.execute(
                action="tree",
                path=project_path,
                max_depth=3,
            )
            if result["success"]:
                return result["data"]["tree"]
            return "Could not read project structure"
        except Exception as e:
            logger.error(f"Error getting project structure: {e}")
            return str(e)

    def analyze(self, project_path: str) -> Dict[str, Any]:
        """
        Analyze project structure and provide recommendations.

        Args:
            project_path: Path to project root

        Returns:
            Analysis result
        """
        project_path = str(Path(project_path).resolve())
        logger.info(f"Analyzing project at {project_path}")

        try:
            # Check for cached analysis
            cached = self.memory.get_analysis(project_path, "full")
            if cached:
                logger.info("Using cached analysis")
                return {
                    "success": True,
                    "cached": True,
                    "analysis": cached,
                }

            # Get project structure
            structure = self.get_project_structure(project_path)

            # Detect tech stack
            tech_stack = self.detect_tech_stack(project_path)
            tech_str = "\n".join(
                f"- {tech}: {', '.join(files)}"
                for tech, files in tech_stack.items()
            )

            if not tech_str:
                tech_str = "Unable to detect specific technologies"

            # Format prompt
            prompt_input = f"{structure}\n\nDetected technologies:\n{tech_str}"
            user_prompt = Prompts.format_project_analysis(prompt_input)

            # Get context
            context = self.memory.get_context(limit=2)
            if context != "No previous conversations.":
                user_prompt = Prompts.format_with_context(user_prompt, context)

            # Call AI
            messages = [
                {
                    "role": "system",
                    "content": Prompts.get_system_prompt(PromptMode.PROJECT_ANALYSIS)
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ]

            response = self.client.chat_completion(messages)

            # Cache result
            analysis_data = {
                "tech_stack": tech_stack,
                "structure": structure,
                "analysis": response,
            }
            self.memory.save_analysis(project_path, "full", analysis_data)

            # Store conversation
            self.memory.add_conversation(
                user_message=f"Analyze: {project_path}",
                ai_response=response,
                mode="project_analysis",
                metadata={
                    "project_path": project_path,
                    "tech_stack": list(tech_stack.keys()),
                },
            )

            logger.info("Project analysis complete")
            return {
                "success": True,
                "cached": False,
                "tech_stack": tech_stack,
                "analysis": response,
            }

        except NvidiaAPIError as e:
            logger.error(f"API error during analysis: {e}")
            return {
                "success": False,
                "error": str(e),
            }

        except Exception as e:
            logger.error(f"Unexpected error during analysis: {e}")
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
            }

    def get_deployment_suggestions(self, tech_stack: List[str]) -> List[str]:
        """
        Get deployment suggestions based on tech stack.

        Args:
            tech_stack: Detected technologies

        Returns:
            List of deployment suggestions
        """
        suggestions = []

        deployment_map = {
            "python": ["Docker", "AWS EC2", "Heroku", "Railway"],
            "nodejs": ["Docker", "Vercel", "AWS EC2", "Heroku"],
            "docker": ["Docker", "Kubernetes", "Docker Compose"],
            "kubernetes": ["AWS EKS", "Google GKE", "Azure AKS"],
            "ci_cd": ["GitHub Actions", "GitLab CI", "Jenkins"],
        }

        seen = set()
        for tech in tech_stack:
            if tech in deployment_map:
                for suggestion in deployment_map[tech]:
                    if suggestion not in seen:
                        suggestions.append(suggestion)
                        seen.add(suggestion)

        if not suggestions:
            suggestions = [
                "Docker containerization",
                "CI/CD pipeline setup",
                "Cloud deployment platform",
            ]

        return suggestions
