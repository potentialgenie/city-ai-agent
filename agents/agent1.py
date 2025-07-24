from typing import Dict, Any, List
from langchain.agents import create_react_agent, AgentExecutor
from langchain.memory import ConversationBufferMemory
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage
from langchain import hub

from tools.city_tools import AGENT_1_TOOLS
from config import Config

class CityQueryAgent:
    """
    Agent-1: Query Answering Agent
    
    This agent answers user queries about Bangalore using various tools:
    - Weather API
    - Google Maps API  
    - X (Twitter) Mock Data
    - Vector Database for historical data
    """
    
    def __init__(self):
        # Initialize Gemini 2.0 Flash LLM
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=Config.GOOGLE_API_KEY,
            temperature=0.3,
            max_tokens=1000
        )
        
        # Initialize memory for conversation context
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # System prompt for the agent
        self.system_prompt = """You are a helpful AI assistant specializing in Bangalore (Bengaluru) city information. 
You have access to various tools to help answer questions about:

- Weather conditions and forecasts
- Traffic conditions and transportation
- Location information and nearby places
- Social media trends and discussions
- Civic issues and city updates
- Historical data from the city's knowledge base

Guidelines:
1. Always provide accurate, helpful, and up-to-date information
2. Use multiple tools when necessary to give comprehensive answers
3. Be specific about locations within Bangalore when relevant
4. If you can't find current information, check the knowledge base for historical patterns
5. Present information in a clear, organized manner
6. Suggest practical alternatives when appropriate
7. Be aware of the local context and culture of Bangalore

Remember: You are serving residents and visitors of Bangalore, so be helpful and considerate.

You have access to the following tools:
{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought: {agent_scratchpad}"""

        # Create a proper prompt template for ReAct agent
        from langchain.prompts import PromptTemplate
        
        prompt_template = PromptTemplate(
            input_variables=["tools", "tool_names", "input", "agent_scratchpad"],
            template=self.system_prompt
        )
        
        # Create the ReAct agent
        agent = create_react_agent(
            llm=self.llm,
            tools=AGENT_1_TOOLS,
            prompt=prompt_template
        )
        
        # Initialize the agent executor
        self.agent = AgentExecutor(
            agent=agent,
            tools=AGENT_1_TOOLS,
            verbose=True,
            max_iterations=5,
            handle_parsing_errors=True
        )
    
    def query(self, user_question: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process a user query and return a comprehensive response
        
        Args:
            user_question: The user's question
            context: Optional context information
        
        Returns:
            Dictionary containing the response and metadata
        """
        try:
            # Add context to the question if provided
            if context:
                enhanced_question = f"Context: {context}\n\nQuestion: {user_question}"
            else:
                enhanced_question = user_question
            
            # Add system prompt context
            full_prompt = f"{self.system_prompt}\n\nUser Question: {enhanced_question}"
            
            # Get response from the agent
            response = self.agent.invoke({"input": full_prompt})
            agent_response = response.get("output", str(response))
            
            return {
                "status": "success",
                "response": agent_response,
                "query": user_question,
                "agent": "Agent-1 (Query Agent)",
                "tools_used": self._extract_tools_used(),
                "context": context
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "query": user_question,
                "agent": "Agent-1 (Query Agent)"
            }
    
    def get_weather_update(self, location: str = "Bangalore") -> Dict[str, Any]:
        """Get comprehensive weather update for a location"""
        try:
            query = f"Give me a comprehensive weather update for {location} including current conditions, any alerts, and what I should know for today"
            return self.query(query)
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def get_traffic_update(self, area: str = None) -> Dict[str, Any]:
        """Get traffic conditions and recommendations"""
        try:
            if area:
                query = f"What are the current traffic conditions in {area}, Bangalore? What routes should I avoid and what are the alternatives?"
            else:
                query = "What are the current traffic conditions in Bangalore? Which areas should I avoid and what are the best routes?"
            return self.query(query)
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def find_places(self, place_type: str, location: str = "Bangalore") -> Dict[str, Any]:
        """Find specific types of places near a location"""
        try:
            query = f"Help me find {place_type} near {location}. Give me options with details like location, ratings, and how to get there."
            return self.query(query)
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def get_city_updates(self, topic: str = None) -> Dict[str, Any]:
        """Get current city updates and social media discussions"""
        try:
            if topic:
                query = f"What are the latest updates and discussions about {topic} in Bangalore? Check social media trends and any relevant information."
            else:
                query = "What are the trending topics and important updates happening in Bangalore right now? Include social media trends and civic issues."
            return self.query(query)
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def plan_journey(self, origin: str, destination: str, preferences: str = None) -> Dict[str, Any]:
        """Plan a journey with traffic and weather considerations"""
        try:
            base_query = f"Help me plan a journey from {origin} to {destination} in Bangalore. Consider current traffic conditions, weather, and give me the best route options."
            
            if preferences:
                query = f"{base_query} My preferences: {preferences}"
            else:
                query = base_query
                
            return self.query(query)
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def emergency_info(self, emergency_type: str, location: str) -> Dict[str, Any]:
        """Get emergency-related information"""
        try:
            query = f"I need emergency help for {emergency_type} near {location} in Bangalore. Find nearby hospitals, police stations, or relevant emergency services. Also check for any current alerts or issues in the area."
            return self.query(query)
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def _extract_tools_used(self) -> List[str]:
        """Extract which tools were used in the last query (simplified version)"""
        # This is a simplified implementation
        # In a real system, you'd track tool usage more precisely
        return ["weather", "maps", "social_media", "vector_database"]
    
    def reset_conversation(self):
        """Reset the conversation memory"""
        self.memory.clear()
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the conversation history"""
        try:
            messages = self.memory.chat_memory.messages
            history = []
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    history.append({"role": "user", "content": msg.content})
                else:
                    history.append({"role": "assistant", "content": msg.content})
            return history
        except Exception as e:
            return []

# Create a global instance for easy import
query_agent = CityQueryAgent() 