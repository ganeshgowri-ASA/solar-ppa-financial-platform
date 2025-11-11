"""
Context Manager for GenSpark AI

Manages project context, conversation history, and relevant data for AI interactions.
Provides context injection and retrieval for intelligent responses.
"""

import json
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
import pickle

logger = logging.getLogger(__name__)


@dataclass
class Message:
    """Conversation message"""
    role: str  # 'user', 'assistant', 'system'
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """Create from dictionary"""
        data = data.copy()
        if 'timestamp' in data:
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


@dataclass
class Conversation:
    """Conversation thread"""
    id: str
    title: str
    messages: List[Message] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None):
        """Add message to conversation"""
        message = Message(
            role=role,
            content=content,
            metadata=metadata or {}
        )
        self.messages.append(message)
        self.updated_at = datetime.now()

    def get_messages(self, limit: Optional[int] = None) -> List[Message]:
        """Get messages, optionally limited"""
        if limit:
            return self.messages[-limit:]
        return self.messages

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'messages': [msg.to_dict() for msg in self.messages],
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'metadata': self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Conversation':
        """Create from dictionary"""
        data = data.copy()
        data['messages'] = [Message.from_dict(m) for m in data.get('messages', [])]
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        return cls(**data)


@dataclass
class ProjectContext:
    """Solar PPA project context"""
    project_id: str
    project_name: str
    site_info: Dict[str, Any] = field(default_factory=dict)
    system_design: Dict[str, Any] = field(default_factory=dict)
    financial_metrics: Dict[str, Any] = field(default_factory=dict)
    risk_assessment: Dict[str, Any] = field(default_factory=dict)
    components: Dict[str, Any] = field(default_factory=dict)
    sensitivity_analysis: Dict[str, Any] = field(default_factory=dict)
    optimization_results: Dict[str, Any] = field(default_factory=dict)
    reports: Dict[str, Any] = field(default_factory=dict)
    custom_data: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ProjectContext':
        """Create from dictionary"""
        return cls(**data)

    def get_summary(self) -> str:
        """Get project summary for AI context"""
        summary_parts = [
            f"Project: {self.project_name} (ID: {self.project_id})",
            ""
        ]

        if self.site_info:
            summary_parts.append("Site Information:")
            for key, value in self.site_info.items():
                summary_parts.append(f"  - {key}: {value}")
            summary_parts.append("")

        if self.system_design:
            summary_parts.append("System Design:")
            for key, value in self.system_design.items():
                summary_parts.append(f"  - {key}: {value}")
            summary_parts.append("")

        if self.financial_metrics:
            summary_parts.append("Financial Metrics:")
            for key, value in self.financial_metrics.items():
                summary_parts.append(f"  - {key}: {value}")
            summary_parts.append("")

        return "\n".join(summary_parts)


class ContextManager:
    """
    Manages project context and conversation history

    Features:
    - Project context storage and retrieval
    - Conversation history management
    - Context injection for AI prompts
    - Persistent storage
    - Context search and filtering
    """

    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize context manager

        Args:
            storage_path: Path for persistent storage
        """
        self.storage_path = Path(storage_path) if storage_path else Path.home() / ".genspark" / "contexts"
        self.storage_path.mkdir(parents=True, exist_ok=True)

        self.projects: Dict[str, ProjectContext] = {}
        self.conversations: Dict[str, Conversation] = {}
        self.active_project_id: Optional[str] = None
        self.active_conversation_id: Optional[str] = None

        self._load_contexts()

    def _load_contexts(self):
        """Load contexts from storage"""
        try:
            # Load projects
            projects_file = self.storage_path / "projects.pkl"
            if projects_file.exists():
                with open(projects_file, 'rb') as f:
                    self.projects = pickle.load(f)
                logger.info(f"Loaded {len(self.projects)} projects")

            # Load conversations
            conversations_file = self.storage_path / "conversations.pkl"
            if conversations_file.exists():
                with open(conversations_file, 'rb') as f:
                    self.conversations = pickle.load(f)
                logger.info(f"Loaded {len(self.conversations)} conversations")

        except Exception as e:
            logger.error(f"Error loading contexts: {str(e)}")

    def _save_contexts(self):
        """Save contexts to storage"""
        try:
            # Save projects
            projects_file = self.storage_path / "projects.pkl"
            with open(projects_file, 'wb') as f:
                pickle.dump(self.projects, f)

            # Save conversations
            conversations_file = self.storage_path / "conversations.pkl"
            with open(conversations_file, 'wb') as f:
                pickle.dump(self.conversations, f)

            logger.info("Contexts saved successfully")

        except Exception as e:
            logger.error(f"Error saving contexts: {str(e)}")

    # Project management
    def create_project(
        self,
        project_id: str,
        project_name: str,
        **kwargs
    ) -> ProjectContext:
        """Create new project context"""
        project = ProjectContext(
            project_id=project_id,
            project_name=project_name,
            **kwargs
        )
        self.projects[project_id] = project
        self.active_project_id = project_id
        self._save_contexts()
        logger.info(f"Created project: {project_name}")
        return project

    def get_project(self, project_id: str) -> Optional[ProjectContext]:
        """Get project context"""
        return self.projects.get(project_id)

    def update_project(self, project_id: str, **updates):
        """Update project context"""
        if project_id in self.projects:
            project = self.projects[project_id]
            for key, value in updates.items():
                if hasattr(project, key):
                    setattr(project, key, value)
            self._save_contexts()
            logger.info(f"Updated project: {project_id}")
        else:
            logger.warning(f"Project not found: {project_id}")

    def set_active_project(self, project_id: str):
        """Set active project"""
        if project_id in self.projects:
            self.active_project_id = project_id
            logger.info(f"Set active project: {project_id}")
        else:
            logger.warning(f"Project not found: {project_id}")

    def get_active_project(self) -> Optional[ProjectContext]:
        """Get active project"""
        if self.active_project_id:
            return self.projects.get(self.active_project_id)
        return None

    def list_projects(self) -> List[Dict[str, str]]:
        """List all projects"""
        return [
            {
                'id': project.project_id,
                'name': project.project_name
            }
            for project in self.projects.values()
        ]

    # Conversation management
    def create_conversation(
        self,
        conversation_id: str,
        title: str,
        **kwargs
    ) -> Conversation:
        """Create new conversation"""
        conversation = Conversation(
            id=conversation_id,
            title=title,
            **kwargs
        )
        self.conversations[conversation_id] = conversation
        self.active_conversation_id = conversation_id
        self._save_contexts()
        logger.info(f"Created conversation: {title}")
        return conversation

    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """Get conversation"""
        return self.conversations.get(conversation_id)

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict] = None
    ):
        """Add message to conversation"""
        if conversation_id in self.conversations:
            self.conversations[conversation_id].add_message(role, content, metadata)
            self._save_contexts()
        else:
            logger.warning(f"Conversation not found: {conversation_id}")

    def get_conversation_history(
        self,
        conversation_id: str,
        limit: Optional[int] = None
    ) -> List[Message]:
        """Get conversation history"""
        conversation = self.get_conversation(conversation_id)
        if conversation:
            return conversation.get_messages(limit)
        return []

    def set_active_conversation(self, conversation_id: str):
        """Set active conversation"""
        if conversation_id in self.conversations:
            self.active_conversation_id = conversation_id
            logger.info(f"Set active conversation: {conversation_id}")
        else:
            logger.warning(f"Conversation not found: {conversation_id}")

    def get_active_conversation(self) -> Optional[Conversation]:
        """Get active conversation"""
        if self.active_conversation_id:
            return self.conversations.get(self.active_conversation_id)
        return None

    def list_conversations(self) -> List[Dict[str, str]]:
        """List all conversations"""
        return [
            {
                'id': conv.id,
                'title': conv.title,
                'updated_at': conv.updated_at.isoformat()
            }
            for conv in sorted(
                self.conversations.values(),
                key=lambda c: c.updated_at,
                reverse=True
            )
        ]

    # Context injection
    def get_context_for_prompt(
        self,
        include_project: bool = True,
        include_conversation: bool = True,
        conversation_limit: int = 10,
        specific_fields: Optional[List[str]] = None
    ) -> str:
        """
        Get formatted context for AI prompt

        Args:
            include_project: Include project context
            include_conversation: Include conversation history
            conversation_limit: Max messages to include
            specific_fields: Specific project fields to include

        Returns:
            Formatted context string
        """
        context_parts = []

        # Project context
        if include_project and self.active_project_id:
            project = self.get_active_project()
            if project:
                if specific_fields:
                    context_parts.append("Project Context:")
                    for field in specific_fields:
                        if hasattr(project, field):
                            value = getattr(project, field)
                            if value:
                                context_parts.append(f"{field}:")
                                context_parts.append(json.dumps(value, indent=2))
                                context_parts.append("")
                else:
                    context_parts.append(project.get_summary())

        # Conversation history
        if include_conversation and self.active_conversation_id:
            messages = self.get_conversation_history(
                self.active_conversation_id,
                limit=conversation_limit
            )
            if messages:
                context_parts.append("Recent Conversation:")
                for msg in messages:
                    context_parts.append(f"{msg.role}: {msg.content[:200]}...")
                context_parts.append("")

        return "\n".join(context_parts)

    def get_relevant_context(
        self,
        query: str,
        max_length: int = 2000
    ) -> str:
        """
        Get relevant context based on query

        Args:
            query: User query
            max_length: Maximum context length

        Returns:
            Relevant context string
        """
        # Simple keyword-based relevance
        # In production, use embeddings and semantic search
        context_parts = []
        total_length = 0

        project = self.get_active_project()
        if project:
            query_lower = query.lower()

            # Check relevance for each field
            relevant_fields = []

            if any(word in query_lower for word in ['site', 'location', 'area', 'roof']):
                relevant_fields.append('site_info')

            if any(word in query_lower for word in ['system', 'design', 'capacity', 'panel', 'inverter']):
                relevant_fields.append('system_design')
                relevant_fields.append('components')

            if any(word in query_lower for word in ['financial', 'cost', 'revenue', 'npv', 'irr', 'lcoe']):
                relevant_fields.append('financial_metrics')

            if any(word in query_lower for word in ['risk', 'uncertainty', 'probability']):
                relevant_fields.append('risk_assessment')

            if any(word in query_lower for word in ['sensitivity', 'scenario', 'variable']):
                relevant_fields.append('sensitivity_analysis')

            # Add relevant fields
            for field in relevant_fields:
                if hasattr(project, field):
                    value = getattr(project, field)
                    if value:
                        field_text = f"{field}:\n{json.dumps(value, indent=2)}\n"
                        if total_length + len(field_text) <= max_length:
                            context_parts.append(field_text)
                            total_length += len(field_text)

        return "\n".join(context_parts)

    # Utility methods
    def export_project(self, project_id: str, file_path: str):
        """Export project to JSON file"""
        project = self.get_project(project_id)
        if project:
            with open(file_path, 'w') as f:
                json.dump(project.to_dict(), f, indent=2)
            logger.info(f"Exported project to {file_path}")
        else:
            logger.warning(f"Project not found: {project_id}")

    def import_project(self, file_path: str) -> Optional[ProjectContext]:
        """Import project from JSON file"""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            project = ProjectContext.from_dict(data)
            self.projects[project.project_id] = project
            self._save_contexts()
            logger.info(f"Imported project: {project.project_name}")
            return project
        except Exception as e:
            logger.error(f"Error importing project: {str(e)}")
            return None

    def clear_all(self):
        """Clear all contexts"""
        self.projects.clear()
        self.conversations.clear()
        self.active_project_id = None
        self.active_conversation_id = None
        self._save_contexts()
        logger.info("All contexts cleared")


# Singleton instance
_context_manager_instance: Optional[ContextManager] = None


def get_context_manager(storage_path: Optional[str] = None) -> ContextManager:
    """Get singleton context manager instance"""
    global _context_manager_instance
    if _context_manager_instance is None:
        _context_manager_instance = ContextManager(storage_path)
    return _context_manager_instance
