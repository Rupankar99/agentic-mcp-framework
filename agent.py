"""
Main MCPAgent class for LangChain-based agents with MCP tool integration
"""

import logging
from typing import Any, Dict, Optional
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.language_models import BaseChatModel
from langchain.memory import ConversationBufferMemory
from .types import AgentState
from .registry import MCPToolRegistry

logger = logging.getLogger(__name__)


class MCPAgent:
    """LangChain-based agent with MCP tool integration"""
    
    def __init__(
        self,
        llm: BaseChatModel,
        tool_registry: MCPToolRegistry,
        system_prompt: Optional[str] = None,
        memory: Optional[ConversationBufferMemory] = None,
        max_iterations: int = 15,
        verbose: bool = True
    ):
        self.llm = llm
        self.tool_registry = tool_registry
        self.system_prompt = system_prompt or self._default_system_prompt()
        self.memory = memory or ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        self.max_iterations = max_iterations
        self.verbose = verbose
        self.state = AgentState.IDLE
        self._agent_executor: Optional[AgentExecutor] = None
        
    def _default_system_prompt(self) -> str:
        return """You are an AI agent with access to various tools through MCP (Model Context Protocol) servers.

Your capabilities:
- Access to multiple specialized tool servers
- Ability to chain tool calls for complex tasks
- Clear reasoning about which tools to use

Guidelines:
1. Think step-by-step about the user's request
2. Use available tools when needed to gather information or perform actions
3. Explain your reasoning and what you're doing
4. Provide clear, accurate, and helpful responses
5. If you're unsure, say so and suggest alternatives

Always be helpful, accurate, and transparent about your actions."""
    
    def _create_prompt(self) -> ChatPromptTemplate:
        """Create the agent prompt template"""
        return ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
    
    async def initialize(self) -> None:
        """Initialize the agent and create the executor"""
        tools = self.tool_registry.get_all_tools()
        
        if not tools:
            logger.warning("No tools available for agent")
        
        prompt = self._create_prompt()
        
        # Create the agent
        agent = create_openai_tools_agent(self.llm, tools, prompt)
        
        # Create executor
        self._agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            memory=self.memory,
            verbose=self.verbose,
            max_iterations=self.max_iterations,
            handle_parsing_errors=True,
            return_intermediate_steps=True
        )
        
        logger.info(f"Agent initialized with {len(tools)} tools")
        
    async def run(self, user_input: str) -> Dict[str, Any]:
        """Execute the agent with user input"""
        if not self._agent_executor:
            await self.initialize()
        
        self.state = AgentState.THINKING
        
        try:
            result = await self._agent_executor.ainvoke({"input": user_input})
            self.state = AgentState.COMPLETED
            return result
        except Exception as e:
            self.state = AgentState.ERROR
            logger.error(f"Agent execution failed: {e}")
            raise
    
    def reset_memory(self) -> None:
        """Clear conversation memory"""
        self.memory.clear()
        self.state = AgentState.IDLE