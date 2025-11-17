"""
Multi-agent orchestrator for complex workflows
"""

import logging
from typing import Any, Callable, Dict
from .agent import MCPAgent

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """Orchestrates multiple MCP agents for complex workflows"""
    
    def __init__(self):
        self.agents: Dict[str, MCPAgent] = {}
        self.workflows: Dict[str, Callable] = {}
        
    def register_agent(self, name: str, agent: MCPAgent) -> None:
        """Register a named agent"""
        self.agents[name] = agent
        logger.info(f"Registered agent: {name}")
        
    def register_workflow(self, name: str, workflow: Callable) -> None:
        """Register a workflow function"""
        self.workflows[name] = workflow
        logger.info(f"Registered workflow: {name}")
        
    async def execute_workflow(self, workflow_name: str, **kwargs) -> Any:
        """Execute a registered workflow"""
        if workflow_name not in self.workflows:
            raise ValueError(f"Workflow '{workflow_name}' not found")
        
        workflow = self.workflows[workflow_name]
        return await workflow(self.agents, **kwargs)
    
    async def delegate_task(
        self,
        from_agent: str,
        to_agent: str,
        task: str
    ) -> Dict[str, Any]:
        """Delegate a task from one agent to another"""
        if to_agent not in self.agents:
            raise ValueError(f"Agent '{to_agent}' not found")
        
        logger.info(f"Delegating task from '{from_agent}' to '{to_agent}': {task}")
        target_agent = self.agents[to_agent]
        return await target_agent.run(task)