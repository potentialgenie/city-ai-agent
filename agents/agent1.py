from typing import Dict, Any, List
from langchain.agents import create_react_agent, AgentExecutor
from langchain.memory import ConversationBufferMemory
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage
from langchain import hub

from tools.city_tools import AGENT_1_TOOLS
from config import Config

# Import the enhanced agent
from agents.enhanced_agent1 import EnhancedCityQueryAgent

class CityQueryAgent:
    """
    Agent-1: Query Answering Agent (Enhanced Version)
    
    This agent answers user queries about Bangalore using:
    - Hybrid routing (conversational vs data queries)
    - Context enrichment from Agent-2's processed documents
    - Smart tool usage (context first, tools if needed)
    - Real APIs: Weather, Google Maps, News
    """
    
    def __init__(self):
        # Use the enhanced agent as the core implementation
        self.enhanced_agent = EnhancedCityQueryAgent()
        
        # Backward compatibility properties
        self.llm = self.enhanced_agent.react_llm
        self.memory = self.enhanced_agent.memory
        self.tools = AGENT_1_TOOLS
        
        print("🚀 Agent-1 initialized with enhanced hybrid architecture")
    
    def query(self, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process user query with enhanced hybrid routing
        
        Args:
            user_input: User's question about Bangalore
            context: Optional additional context
            
        Returns:
            Dictionary with response and metadata (for API compatibility)
        """
        try:
            # Get response from enhanced agent
            response = self.enhanced_agent.query(user_input, context)
            
            # Get analysis stats for tools used
            stats = self.enhanced_agent.get_analysis_stats()
            
            # Return in expected API format
            return {
                "status": "success",
                "response": response,
                "query": user_input,
                "agent": "Agent-1 (Enhanced Hybrid Agent)",
                "tools_used": self._extract_tools_used(),
                "context": context
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "response": f"I apologize, I encountered an error: {str(e)}. Please try again.",
                "query": user_input,
                "agent": "Agent-1 (Enhanced Hybrid Agent)",
                "tools_used": [],
                "context": context
            }
    
    def _extract_tools_used(self) -> List[str]:
        """Extract which tools were potentially used"""
        # Since we use hybrid routing, we can indicate the approach used
        return ["hybrid_routing", "context_enrichment", "real_apis"]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get agent statistics and status"""
        return self.enhanced_agent.get_analysis_stats()
    
    def reset_conversation(self):
        """Reset conversation memory"""
        self.enhanced_agent.reset_conversation()
    
    def test_routing(self):
        """Test the hybrid routing system"""
        return self.enhanced_agent.test_hybrid_routing()

# Initialize the main agent instance
query_agent = CityQueryAgent()