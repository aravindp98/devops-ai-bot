"""Knowledge base system with official documentation sources."""
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import json


class DocSource(Enum):
    """Official documentation sources."""
    AWS = "AWS Official Documentation"
    AZURE = "Microsoft Azure Documentation"
    GCP = "Google Cloud Documentation"
    KUBERNETES = "Kubernetes Official Docs"
    DOCKER = "Docker Official Documentation"
    TERRAFORM = "Terraform Official Docs"
    GITHUB_ACTIONS = "GitHub Actions Documentation"
    GITLAB_CI = "GitLab CI/CD Documentation"
    JENKINS = "Jenkins Official Documentation"
    PROMETHEUS = "Prometheus Monitoring Docs"
    ELK_STACK = "ELK Stack Official Documentation"
    HELM = "Helm Official Documentation"


@dataclass
class Document:
    """Represents a single documentation resource."""
    id: str
    title: str
    source: DocSource
    url: str
    category: str  # e.g., "networking", "deployment", "monitoring"
    summary: str
    key_concepts: List[str]
    difficulty: str  # "beginner", "intermediate", "advanced"
    prerequisites: List[str]  # What you need to know first
    content_points: List[str]  # Key takeaways


class KnowledgeBase:
    """Central knowledge base with official documentation."""

    def __init__(self):
        """Initialize knowledge base."""
        self.documents: Dict[str, Document] = {}
        self.learning_paths: Dict[str, List[str]] = {}  # concept -> doc IDs
        self._initialize_core_docs()

    def _initialize_core_docs(self):
        """Initialize with official documentation references."""
        docs = [
            # Docker - Basics
            Document(
                id="docker-what-is",
                title="What is Docker?",
                source=DocSource.DOCKER,
                url="https://docs.docker.com/get-started/overview/",
                category="containerization",
                difficulty="beginner",
                prerequisites=[],
                summary="Docker packages your app with all dependencies so it runs the same everywhere",
                key_concepts=[
                    "Container - like a lightweight VM",
                    "Image - blueprint for a container",
                    "Dockerfile - recipe to build an image"
                ],
                content_points=[
                    "Containers are lightweight (MB not GB)",
                    "Images are like frozen states of code + dependencies",
                    "Same image runs on laptop, server, cloud the same way"
                ]
            ),

            Document(
                id="docker-dockerfile",
                title="Writing a Dockerfile",
                source=DocSource.DOCKER,
                url="https://docs.docker.com/engine/reference/builder/",
                category="containerization",
                difficulty="beginner",
                prerequisites=["docker-what-is"],
                summary="Dockerfile is like cooking instructions - Docker follows them step by step",
                key_concepts=[
                    "FROM - start with a base image",
                    "RUN - execute commands",
                    "COPY - add files",
                    "EXPOSE - open ports",
                    "CMD - what to run"
                ],
                content_points=[
                    "FROM is like saying 'start with Python 3.9'",
                    "Each instruction creates a layer (like stacks)",
                    "Order matters - put things that change last"
                ]
            ),

            # Kubernetes - Basics
            Document(
                id="k8s-what-is",
                title="What is Kubernetes?",
                source=DocSource.KUBERNETES,
                url="https://kubernetes.io/docs/concepts/overview/",
                category="orchestration",
                difficulty="beginner",
                prerequisites=[],
                summary="Kubernetes is like a manager that runs and scales containers automatically",
                key_concepts=[
                    "Orchestration - managing many containers",
                    "Pod - smallest unit (1+ containers)",
                    "Node - a machine (laptop, server, VM)",
                    "Cluster - group of nodes"
                ],
                content_points=[
                    "Kubernetes watches your containers 24/7",
                    "If container crashes, K8s restarts it",
                    "If you need more copies, K8s runs them",
                    "Load balancing happens automatically"
                ]
            ),

            Document(
                id="k8s-pods",
                title="Understanding Pods",
                source=DocSource.KUBERNETES,
                url="https://kubernetes.io/docs/concepts/workloads/pods/",
                category="orchestration",
                difficulty="beginner",
                prerequisites=["k8s-what-is"],
                summary="A Pod is the smallest unit in Kubernetes - usually 1 container",
                key_concepts=[
                    "Pod = wrapper around container(s)",
                    "Containers in same pod share network",
                    "Ephemeral - pods can be deleted anytime"
                ],
                content_points=[
                    "Pod has its own IP address",
                    "Containers in pod talk via localhost",
                    "Don't create pods directly - use Deployments"
                ]
            ),

            # AWS - Basics
            Document(
                id="aws-what-is",
                title="What is AWS?",
                source=DocSource.AWS,
                url="https://aws.amazon.com/getting-started/",
                category="cloud",
                difficulty="beginner",
                prerequisites=[],
                summary="AWS is Amazon's cloud - rent computers, storage, databases instead of buying them",
                key_concepts=[
                    "IaaS - Infrastructure as a Service (rent machines)",
                    "Region - geographic location",
                    "AZ - Availability Zone (data center)",
                    "Services - 200+ tools to build with"
                ],
                content_points=[
                    "Pay only for what you use",
                    "Regions are spread across world for low latency",
                    "Multiple AZs in region for high availability",
                    "Can scale from 1 to millions of users"
                ]
            ),

            Document(
                id="aws-ec2",
                title="AWS EC2 - Virtual Machines",
                source=DocSource.AWS,
                url="https://docs.aws.amazon.com/ec2/",
                category="cloud",
                difficulty="beginner",
                prerequisites=["aws-what-is"],
                summary="EC2 is renting a virtual computer - specify CPU, RAM, storage",
                key_concepts=[
                    "Instance - one virtual computer",
                    "Instance type - size (t2.micro, t2.small, etc)",
                    "AMI - image to start from",
                    "Key pair - like password to login"
                ],
                content_points=[
                    "t2.micro is free tier (great for learning)",
                    "Pay per hour instance runs",
                    "Can attach storage to instance",
                    "Created in specific Availability Zone"
                ]
            ),

            Document(
                id="vpc-networking",
                title="VPC - Virtual Network",
                source=DocSource.AWS,
                url="https://docs.aws.amazon.com/vpc/",
                category="networking",
                difficulty="intermediate",
                prerequisites=["aws-ec2"],
                summary="VPC is your private network in AWS - control which machines can talk to each other",
                key_concepts=[
                    "VPC - your private network",
                    "Subnet - division of VPC (public/private)",
                    "Security Group - firewall for instances",
                    "CIDR - IP address notation (10.0.0.0/16)"
                ],
                content_points=[
                    "Public subnet - accessible from internet",
                    "Private subnet - hidden from internet",
                    "Security Group controls incoming/outgoing traffic",
                    "Each region gets default VPC"
                ]
            ),

            # CI/CD
            Document(
                id="cicd-basics",
                title="What is CI/CD?",
                source=DocSource.GITHUB_ACTIONS,
                url="https://docs.github.com/en/actions/learn-github-actions",
                category="cicd",
                difficulty="beginner",
                prerequisites=[],
                summary="CI/CD automates testing and deployment - push code → tests run → deploy automatically",
                key_concepts=[
                    "CI - Continuous Integration (test every change)",
                    "CD - Continuous Deployment (ship to prod automatically)",
                    "Pipeline - sequence of steps",
                    "Trigger - what starts the pipeline"
                ],
                content_points=[
                    "Catch bugs early with automatic testing",
                    "Deploy without manual steps",
                    "Faster feedback to developers",
                    "Anyone can see build status"
                ]
            ),

            # Networking
            Document(
                id="network-basics",
                title="Network Basics for DevOps",
                source=DocSource.AWS,
                url="https://aws.amazon.com/what-is/networking/",
                category="networking",
                difficulty="beginner",
                prerequisites=[],
                summary="Networks connect computers - DevOps needs to understand routing, ports, DNS",
                key_concepts=[
                    "IP address - computer's address (like postal code)",
                    "Port - which service (80 for web, 443 for HTTPS)",
                    "DNS - translate example.com to IP",
                    "Load balancer - distribute traffic"
                ],
                content_points=[
                    "192.168.x.x = private IPs (inside networks)",
                    "Public IPs = internet addresses",
                    "Port 0-1023 = system ports",
                    "Port 1024+ = regular apps"
                ]
            ),
        ]

        for doc in docs:
            self.documents[doc.id] = doc

        # Define learning paths
        self.learning_paths = {
            "docker": ["docker-what-is", "docker-dockerfile"],
            "kubernetes": ["docker-what-is", "k8s-what-is", "k8s-pods"],
            "aws": ["aws-what-is", "aws-ec2", "vpc-networking"],
            "cicd": ["cicd-basics"],
            "networking": ["network-basics", "vpc-networking"],
        }

    def get_document(self, doc_id: str) -> Optional[Document]:
        """Get a specific document."""
        return self.documents.get(doc_id)

    def get_learning_path(self, topic: str) -> List[Document]:
        """Get ordered learning path for a topic."""
        doc_ids = self.learning_paths.get(topic.lower(), [])
        return [self.documents[doc_id] for doc_id in doc_ids if doc_id in self.documents]

    def search_by_category(self, category: str) -> List[Document]:
        """Search documents by category."""
        return [doc for doc in self.documents.values() if doc.category == category]

    def search_by_difficulty(self, difficulty: str) -> List[Document]:
        """Search documents by difficulty level."""
        return [doc for doc in self.documents.values() if doc.difficulty == difficulty]

    def get_beginner_docs(self) -> List[Document]:
        """Get all beginner-level documentation."""
        return self.search_by_difficulty("beginner")

    def add_document(self, doc: Document) -> None:
        """Add a new document to knowledge base."""
        self.documents[doc.id] = doc

    def export_for_prompt(self) -> str:
        """Export knowledge base summary for use in prompts."""
        summary = "## Official Documentation Sources Available\n\n"
        for study_path, doc_ids in self.learning_paths.items():
            summary += f"### {study_path.upper()}\n"
            for doc_id in doc_ids:
                doc = self.documents[doc_id]
                summary += f"- {doc.title} ({doc.difficulty})\n"
            summary += "\n"
        return summary


def get_knowledge_base() -> KnowledgeBase:
    """Get or create global knowledge base instance."""
    if not hasattr(get_knowledge_base, "_instance"):
        get_knowledge_base._instance = KnowledgeBase()
    return get_knowledge_base._instance
