"""
AI Orchestrator for GenSpark

Multi-agent coordination and task routing for intelligent automation.
Manages complex workflows involving multiple AI agents and data sources.
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

from genspark_integration.client import GenSparkClient
from genspark_integration.prompt_templates import (
    PromptTemplateManager,
    PromptType,
    PromptTemplate
)
from genspark_integration.response_parser import ResponseParser, ParsedResponse
from genspark_integration.context_manager import ContextManager, get_context_manager

logger = logging.getLogger(__name__)


class TaskType(Enum):
    """Types of tasks the orchestrator can handle"""
    QUESTION_ANSWER = "question_answer"
    REPORT_GENERATION = "report_generation"
    ANALYSIS = "analysis"
    RECOMMENDATION = "recommendation"
    DATA_INTERPRETATION = "data_interpretation"
    OPTIMIZATION = "optimization"
    RISK_ASSESSMENT = "risk_assessment"


class TaskPriority(Enum):
    """Task priority levels"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Task:
    """Task for AI processing"""
    id: str
    type: TaskType
    description: str
    prompt_type: PromptType
    data: Dict[str, Any] = field(default_factory=dict)
    priority: TaskPriority = TaskPriority.MEDIUM
    dependencies: List[str] = field(default_factory=list)
    status: str = "pending"  # pending, running, completed, failed
    result: Optional[Any] = None
    error: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    def mark_running(self):
        """Mark task as running"""
        self.status = "running"
        self.started_at = datetime.now()

    def mark_completed(self, result: Any):
        """Mark task as completed"""
        self.status = "completed"
        self.result = result
        self.completed_at = datetime.now()

    def mark_failed(self, error: str):
        """Mark task as failed"""
        self.status = "failed"
        self.error = error
        self.completed_at = datetime.now()


@dataclass
class Agent:
    """AI agent for specific task type"""
    name: str
    task_types: List[TaskType]
    prompt_type: PromptType
    system_prompt: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2048


class AIOrchestrator:
    """
    Orchestrates multi-agent AI workflows

    Features:
    - Task queue management
    - Agent routing and coordination
    - Dependency resolution
    - Parallel task execution
    - Context injection
    - Result aggregation
    - Error handling and retry logic
    """

    def __init__(
        self,
        client: Optional[GenSparkClient] = None,
        context_manager: Optional[ContextManager] = None
    ):
        """
        Initialize orchestrator

        Args:
            client: GenSpark client instance
            context_manager: Context manager instance
        """
        self.client = client or GenSparkClient()
        self.context_manager = context_manager or get_context_manager()
        self.template_manager = PromptTemplateManager()
        self.parser = ResponseParser()

        self.agents = self._initialize_agents()
        self.task_queue: List[Task] = []
        self.completed_tasks: Dict[str, Task] = {}
        self.running_tasks: Dict[str, Task] = {}

    def _initialize_agents(self) -> Dict[str, Agent]:
        """Initialize specialized agents"""
        return {
            "analyst": Agent(
                name="Financial Analyst",
                task_types=[
                    TaskType.ANALYSIS,
                    TaskType.DATA_INTERPRETATION
                ],
                prompt_type=PromptType.FINANCIAL_ANALYSIS,
                temperature=0.6,
                max_tokens=2500
            ),
            "engineer": Agent(
                name="Systems Engineer",
                task_types=[
                    TaskType.ANALYSIS,
                    TaskType.RECOMMENDATION
                ],
                prompt_type=PromptType.TECHNICAL_FEASIBILITY,
                temperature=0.6,
                max_tokens=2000
            ),
            "risk_specialist": Agent(
                name="Risk Specialist",
                task_types=[
                    TaskType.RISK_ASSESSMENT,
                    TaskType.ANALYSIS
                ],
                prompt_type=PromptType.RISK_ASSESSMENT,
                temperature=0.7,
                max_tokens=2000
            ),
            "optimizer": Agent(
                name="Optimization Consultant",
                task_types=[
                    TaskType.OPTIMIZATION,
                    TaskType.RECOMMENDATION
                ],
                prompt_type=PromptType.OPTIMIZATION_RECOMMENDATIONS,
                temperature=0.7,
                max_tokens=2500
            ),
            "generalist": Agent(
                name="General Assistant",
                task_types=[
                    TaskType.QUESTION_ANSWER,
                    TaskType.REPORT_GENERATION
                ],
                prompt_type=PromptType.QUESTION_ANSWER,
                temperature=0.7,
                max_tokens=2048
            )
        }

    def _select_agent(self, task: Task) -> Agent:
        """Select appropriate agent for task"""
        # Find agents that can handle this task type
        capable_agents = [
            agent for agent in self.agents.values()
            if task.type in agent.task_types
        ]

        if not capable_agents:
            logger.warning(f"No specialized agent for {task.type}, using generalist")
            return self.agents["generalist"]

        # Return first capable agent (could be enhanced with load balancing)
        return capable_agents[0]

    def create_task(
        self,
        task_id: str,
        task_type: TaskType,
        description: str,
        prompt_type: PromptType,
        data: Optional[Dict[str, Any]] = None,
        priority: TaskPriority = TaskPriority.MEDIUM,
        dependencies: Optional[List[str]] = None
    ) -> Task:
        """
        Create new task

        Args:
            task_id: Unique task identifier
            task_type: Type of task
            description: Task description
            prompt_type: Prompt template to use
            data: Task data
            priority: Task priority
            dependencies: List of task IDs this depends on

        Returns:
            Created task
        """
        task = Task(
            id=task_id,
            type=task_type,
            description=description,
            prompt_type=prompt_type,
            data=data or {},
            priority=priority,
            dependencies=dependencies or []
        )

        self.task_queue.append(task)
        logger.info(f"Created task: {task_id} ({task_type.value})")

        return task

    def _check_dependencies(self, task: Task) -> bool:
        """Check if task dependencies are satisfied"""
        for dep_id in task.dependencies:
            if dep_id not in self.completed_tasks:
                return False
            if self.completed_tasks[dep_id].status != "completed":
                return False
        return True

    def _get_next_task(self) -> Optional[Task]:
        """Get next task to execute"""
        # Sort by priority and check dependencies
        sorted_tasks = sorted(
            [t for t in self.task_queue if t.status == "pending"],
            key=lambda x: x.priority.value,
            reverse=True
        )

        for task in sorted_tasks:
            if self._check_dependencies(task):
                return task

        return None

    async def _execute_task(self, task: Task) -> Any:
        """
        Execute single task

        Args:
            task: Task to execute

        Returns:
            Task result
        """
        try:
            task.mark_running()
            self.running_tasks[task.id] = task

            logger.info(f"Executing task: {task.id}")

            # Select agent
            agent = self._select_agent(task)
            logger.info(f"Selected agent: {agent.name}")

            # Get prompt template
            template = self.template_manager.get_template(task.prompt_type)

            # Inject context
            context = self.context_manager.get_context_for_prompt(
                include_project=True,
                include_conversation=False
            )

            # Merge context with task data
            prompt_data = {
                **task.data,
                "context": context
            }

            # Format prompt
            user_prompt = template.format(**prompt_data)

            # Generate response
            response = await self.client.generate(
                prompt=user_prompt,
                system_prompt=template.system_prompt,
                temperature=template.temperature,
                max_tokens=template.max_tokens
            )

            # Parse response
            parsed = self.parser.parse(response)

            # Mark completed
            task.mark_completed(parsed)

            # Move to completed
            self.completed_tasks[task.id] = task
            if task.id in self.running_tasks:
                del self.running_tasks[task.id]

            logger.info(f"Task completed: {task.id}")

            return parsed

        except Exception as e:
            logger.error(f"Task failed: {task.id} - {str(e)}")
            task.mark_failed(str(e))
            self.completed_tasks[task.id] = task
            if task.id in self.running_tasks:
                del self.running_tasks[task.id]
            raise

    async def execute_tasks(self, parallel: bool = True) -> Dict[str, Task]:
        """
        Execute all pending tasks

        Args:
            parallel: Execute tasks in parallel where possible

        Returns:
            Dictionary of completed tasks
        """
        if parallel:
            # Execute tasks in parallel where dependencies allow
            while self.task_queue:
                # Get tasks that can run
                ready_tasks = []
                for task in self.task_queue:
                    if task.status == "pending" and self._check_dependencies(task):
                        ready_tasks.append(task)

                if not ready_tasks:
                    # Check if there are running tasks
                    if not self.running_tasks:
                        # No ready tasks and no running tasks - dependency issue
                        logger.error("Dependency deadlock detected")
                        break
                    # Wait for running tasks
                    await asyncio.sleep(0.1)
                    continue

                # Execute ready tasks in parallel
                tasks_coroutines = [
                    self._execute_task(task)
                    for task in ready_tasks
                ]

                # Remove from queue
                for task in ready_tasks:
                    self.task_queue.remove(task)

                # Execute
                await asyncio.gather(*tasks_coroutines, return_exceptions=True)

        else:
            # Execute tasks sequentially
            while True:
                task = self._get_next_task()
                if not task:
                    break

                self.task_queue.remove(task)
                await self._execute_task(task)

        return self.completed_tasks

    async def execute_workflow(
        self,
        workflow: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Execute predefined workflow

        Args:
            workflow: List of task specifications

        Returns:
            Workflow results
        """
        # Create tasks from workflow
        for task_spec in workflow:
            self.create_task(**task_spec)

        # Execute tasks
        results = await self.execute_tasks()

        # Aggregate results
        return {
            task_id: task.result
            for task_id, task in results.items()
        }

    async def answer_question(
        self,
        question: str,
        use_context: bool = True
    ) -> str:
        """
        Answer question about project

        Args:
            question: User question
            use_context: Use project context

        Returns:
            Answer text
        """
        # Get relevant context
        context = ""
        if use_context:
            context = self.context_manager.get_relevant_context(question)

        # Create task
        task = self.create_task(
            task_id=f"qa_{datetime.now().timestamp()}",
            task_type=TaskType.QUESTION_ANSWER,
            description=f"Answer: {question}",
            prompt_type=PromptType.QUESTION_ANSWER,
            data={
                "question": question,
                "context": context,
                "data": ""
            }
        )

        # Execute
        result = await self._execute_task(task)

        return result.raw_text

    async def generate_report(
        self,
        report_type: PromptType,
        data: Dict[str, Any]
    ) -> ParsedResponse:
        """
        Generate report

        Args:
            report_type: Type of report
            data: Report data

        Returns:
            Parsed report
        """
        task = self.create_task(
            task_id=f"report_{report_type.value}_{datetime.now().timestamp()}",
            task_type=TaskType.REPORT_GENERATION,
            description=f"Generate {report_type.value} report",
            prompt_type=report_type,
            data=data
        )

        result = await self._execute_task(task)
        return result

    async def analyze_data(
        self,
        data: Dict[str, Any],
        analysis_type: str = "general"
    ) -> ParsedResponse:
        """
        Analyze data

        Args:
            data: Data to analyze
            analysis_type: Type of analysis

        Returns:
            Analysis result
        """
        task = self.create_task(
            task_id=f"analysis_{datetime.now().timestamp()}",
            task_type=TaskType.ANALYSIS,
            description=f"{analysis_type} analysis",
            prompt_type=PromptType.DATA_INTERPRETATION,
            data={
                "data": data,
                "context": "",
                "benchmarks": {}
            }
        )

        result = await self._execute_task(task)
        return result

    async def get_recommendations(
        self,
        current_config: Dict[str, Any],
        constraints: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, str]]:
        """
        Get optimization recommendations

        Args:
            current_config: Current configuration
            constraints: Optimization constraints

        Returns:
            List of recommendations
        """
        task = self.create_task(
            task_id=f"recommendations_{datetime.now().timestamp()}",
            task_type=TaskType.RECOMMENDATION,
            description="Get optimization recommendations",
            prompt_type=PromptType.OPTIMIZATION_RECOMMENDATIONS,
            data={
                "current_config": current_config,
                "performance_metrics": {},
                "financial_results": {},
                "constraints": constraints or {},
                "opportunities": []
            }
        )

        result = await self._execute_task(task)
        return self.parser.extract_recommendations(result.raw_text)

    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task status"""
        # Check running tasks
        if task_id in self.running_tasks:
            task = self.running_tasks[task_id]
            return {
                "id": task.id,
                "status": task.status,
                "progress": "running"
            }

        # Check completed tasks
        if task_id in self.completed_tasks:
            task = self.completed_tasks[task_id]
            return {
                "id": task.id,
                "status": task.status,
                "result": task.result if task.status == "completed" else None,
                "error": task.error if task.status == "failed" else None
            }

        # Check queue
        for task in self.task_queue:
            if task.id == task_id:
                return {
                    "id": task.id,
                    "status": task.status,
                    "progress": "queued"
                }

        return None

    def clear_tasks(self):
        """Clear all tasks"""
        self.task_queue.clear()
        self.completed_tasks.clear()
        self.running_tasks.clear()
        logger.info("All tasks cleared")


# Synchronous wrapper
class AIorchestratorSync:
    """Synchronous wrapper for AIOrchestrator"""

    def __init__(self, **kwargs):
        self.orchestrator = AIOrchestrator(**kwargs)
        self._loop = asyncio.get_event_loop()

    def answer_question(self, *args, **kwargs) -> str:
        """Synchronous answer_question method"""
        return self._loop.run_until_complete(
            self.orchestrator.answer_question(*args, **kwargs)
        )

    def generate_report(self, *args, **kwargs) -> ParsedResponse:
        """Synchronous generate_report method"""
        return self._loop.run_until_complete(
            self.orchestrator.generate_report(*args, **kwargs)
        )

    def analyze_data(self, *args, **kwargs) -> ParsedResponse:
        """Synchronous analyze_data method"""
        return self._loop.run_until_complete(
            self.orchestrator.analyze_data(*args, **kwargs)
        )

    def get_recommendations(self, *args, **kwargs) -> List[Dict[str, str]]:
        """Synchronous get_recommendations method"""
        return self._loop.run_until_complete(
            self.orchestrator.get_recommendations(*args, **kwargs)
        )
