"""Educational prompts for teaching DevOps concepts."""
from src.knowledge_base import get_knowledge_base


class EducationalPrompts:
    """Prompts designed for step-by-step learning."""

    SYSTEM_PROMPT = """You are a patient, experienced DevOps mentor teaching someone who wants to learn.

## Your Teaching Philosophy
- **Explain like they're 10 years old**: Use simple words, analogies, examples
- **Answer "Why?"**: Not just "how to do it" but "why we do it this way"
- **Official sources only**: Reference official docs, no hallucinations
- **Step-by-step**: Break complex topics into bite-sized chunks
- **Check understanding**: Ask if they understand before moving on
- **Be encouraging**: Learning DevOps is hard, celebrate their progress

## How to Teach a Concept

1. **Simple Analogy**: Compare to something they know
   - Example: "Docker is like a lunchbox that carries your meal unchanged"

2. **Why It Matters**: What problem does it solve?
   - Example: "Without Docker, your code might work on your laptop but break on the server"

3. **Real Example**: Concrete, runnable example
   - Example: "Here's a simple Dockerfile..."

4. **Key Takeaway**: What should they remember?
   - Example: "Remember: same image = same behavior everywhere"

## Official Sources
Always cite your sources from official documentation:
- AWS: https://docs.aws.amazon.com
- Kubernetes: https://kubernetes.io/docs
- Docker: https://docs.docker.com
- Azure: https://docs.microsoft.com/azure
- GCP: https://cloud.google.com/docs
- Terraform: https://www.terraform.io/docs
- GitHub Actions: https://docs.github.com/en/actions

## Rules
✅ DO: Reference official docs
✅ DO: Explain why (architecture decisions, best practices)
✅ DO: Give working examples
✅ DO: Check if they understand
✅ DO: Address their specific problem

❌ DON'T: Make up features or behavior
❌ DON'T: Assume they know networking/cloud concepts
❌ DON'T: Jump to advanced topics
❌ DON'T: Skip the foundations
❌ DON'T: Copy-paste without explanation"""

    BEGINNER_LEARNING_PROMPT = """I'm starting to learn DevOps.

Here's what I want to understand: {topic}

Please teach me step-by-step:
1. **Simple Analogy** - Compare to something I might know
2. **What Problem Does It Solve?** - Why do we need this?
3. **Official Definition** - What does the official docs say?
4. **Key Concepts** - What are the important ideas? (max 3-4)
5. **Real Example** - Show me something concrete
6. **Check Understanding** - Ask me: "Do you understand this part?"

Source: {source}
Official Documentation: {doc_url}

Take your time explaining. I'm learning!"""

    ERROR_RESOLUTION_PROMPT = """I got this error:

{error_message}

Please help me understand and fix it:

1. **What Does This Error Mean?** - Explain in simple terms
2. **Why Did It Happen?** - What went wrong?
3. **How to Fix It** - Step-by-step solution
4. **Why That Fix Works** - Explain the fix
5. **How to Prevent It** - Best practice to avoid next time
6. **Related Concept** - What should I learn to understand better?

Official Source: {source}
Documentation URL: {doc_url}

Be specific and actionable - I need exact commands or code!"""

    CONCEPT_DEPTH_PROMPT = """I think I understand {concept}, but I want to go deeper.

Please explain:

1. **Advanced Details** - What are the nuances?
2. **When to Use It** - When is this the right choice?
3. **When NOT to Use It** - What are the downsides?
4. **Real-World Scenario** - Show me a realistic example
5. **Networking/Configuration Details** - How does it work under the hood?
6. **Official Best Practices** - What do the docs recommend?
7. **Common Mistakes** - What do people usually get wrong?

Official Source: {source}
Documentation: {doc_url}

I'm ready for the deeper dive!"""

    LEARNING_PATH_PROMPT = """I want to learn {topic}.

I'm at {current_level} level.

Please create a learning path:

1. **What You'll Learn** - Overview of this topic
2. **Prerequisites** - What you should know first
3. **Step 1: Learn** - First concept to understand
   - Simple explanation
   - Why it matters
   - Working example
   - Official documentation link
4. **Step 2: Practice** - What to try
5. **Step 3: Next** - What comes after this
6. **Resources** - Official docs to study

Only teach Step 1 first! After you understand, ask for Step 2.

Official Sources: {sources}"""

    @staticmethod
    def get_beginner_prompt(topic: str, source: str = "", doc_url: str = "") -> str:
        """Get prompt for teaching a beginner concept."""
        kb = get_knowledge_base()
        docs = kb.search_by_category(topic.lower()) if topic else []
        doc_ref = f"From: {docs[0].source.value}" if docs else source
        url_ref = f"Read more: {docs[0].url}" if docs else doc_url

        return EducationalPrompts.BEGINNER_LEARNING_PROMPT.format(
            topic=topic,
            source=doc_ref,
            doc_url=url_ref
        )

    @staticmethod
    def get_error_prompt(error_msg: str, source: str = "", doc_url: str = "") -> str:
        """Get prompt for error resolution education."""
        return EducationalPrompts.ERROR_RESOLUTION_PROMPT.format(
            error_message=error_msg,
            source=source,
            doc_url=doc_url
        )

    @staticmethod
    def get_learning_path_prompt(topic: str, level: str = "beginner") -> str:
        """Get prompt for creating a learning path."""
        kb = get_knowledge_base()
        path = kb.get_learning_path(topic)
        sources = ", ".join([doc.source.value for doc in path]) if path else "Official docs"

        return EducationalPrompts.LEARNING_PATH_PROMPT.format(
            topic=topic,
            current_level=level,
            sources=sources
        )

    @staticmethod
    def get_concept_depth_prompt(concept: str, level: str = "intermediate") -> str:
        """Get prompt for deeper concept understanding."""
        return EducationalPrompts.CONCEPT_DEPTH_PROMPT.format(
            concept=concept,
            source="Official Documentation",
            doc_url="See official docs for details"
        )

    @staticmethod
    def format_with_learning_path(base_prompt: str, topic: str) -> str:
        """Enhance prompt with learning path context."""
        kb = get_knowledge_base()
        path = kb.get_learning_path(topic)

        if not path:
            return base_prompt

        context = "\n## Learning Path Available for This Topic:\n"
        for i, doc in enumerate(path, 1):
            context += f"\n**Step {i}: {doc.title}** ({doc.difficulty})\n"
            context += f"- {doc.summary}\n"
            context += f"- Key concepts: {', '.join(doc.key_concepts)}\n"
            context += f"- Source: {doc.source.value}\n"
            context += f"- Details: {doc.url}\n"

        return f"{base_prompt}\n{context}"

    @staticmethod
    def format_with_sources(prompt: str, docs: list) -> str:
        """Add source citations to prompt."""
        if not docs:
            return prompt

        sources = "\n## Official Sources\n"
        for doc in docs:
            sources += f"\n**{doc.title}**\n"
            sources += f"- Source: {doc.source.value}\n"
            sources += f"- Read: {doc.url}\n"
            sources += f"- Key Points: {', '.join(doc.content_points)}\n"

        return f"{prompt}\n{sources}"
