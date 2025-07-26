#!/usr/bin/env python3
"""
Enhanced Agent-1: Hybrid Query Answering Agent
Implements intelligent routing between conversational and data-needed responses
Enriches queries with Agent-2's processed location documents
"""

from typing import Dict, Any, List, Optional
from langchain.agents import create_react_agent, AgentExecutor
from langchain.memory import ConversationBufferMemory
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage
from langchain import hub
from datetime import datetime

from tools.city_tools import AGENT_1_TOOLS
from agents.query_router import QueryRouter
from agents.context_fetcher import ContextFetcher
from config import Config

class EnhancedCityQueryAgent:
    """
    Enhanced Agent-1: Hybrid Query Answering Agent
    
    Features:
    - Intelligent query routing (conversational vs data-needed)
    - Location extraction and spell correction
    - Context enrichment from Agent-2's processed documents
    - Smart tool usage (context first, tools if insufficient)
    """
    
    def __init__(self):
        """Initialize the enhanced hybrid agent"""
        
        # Initialize core components
        self.query_router = QueryRouter()
        self.context_fetcher = ContextFetcher()
        
        # Initialize conversation LLM (for simple chats)
        self.conversation_llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-lite",
            google_api_key=Config.GOOGLE_API_KEY,
            temperature=0.7,  # More creative for conversation
            max_tokens=500
        )
        
        # Initialize ReAct agent LLM (for data queries)
        self.react_llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-lite",
            google_api_key=Config.GOOGLE_API_KEY,
            temperature=0.3,  # More focused for data queries
            max_tokens=1000
        )
        
        # Initialize memory for conversation continuity
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # Initialize ReAct agent
        self._setup_react_agent()
        
        print("🚀 Enhanced Agent-1 initialized with hybrid architecture")
    
    def _setup_react_agent(self):
        """Setup the ReAct agent for data queries"""
        
        # Enhanced system prompt that uses context first
        self.enhanced_system_prompt = """You are an intelligent assistant for Bangalore city information.

IMPORTANT: You have access to recent local reports and real-time tools.

CONTEXT USAGE STRATEGY:
1. If CONTEXT is provided below, USE IT FIRST to answer the query
2. Only use tools if:
   - Context is insufficient or outdated
   - You need real-time data (current weather, live traffic)
   - User specifically asks for latest information

TRAFFIC TOOL USAGE:
- For traffic queries, extract origin and destination from user input
- Use format: "origin to destination" (e.g., "Koramangala to Whitefield")
- For single location queries, use "Bangalore to location" format
- Examples:
  * User: "traffic from Koramangala to Whitefield" → Input: "Koramangala to Whitefield"
  * User: "traffic in JP Nagar" → Input: "Bangalore to JP Nagar"
  * User: "how's traffic between Indiranagar and HSR Layout" → Input: "Indiranagar to HSR Layout"

AVAILABLE CONTEXT:
{context_summary}

Available tools: {tools}
Tool names: {tool_names}

Use this format:
Thought: Let me think about what information I need
Action: tool_name (only if context is insufficient)
Action Input: input_data
Observation: tool_result
Final Answer: comprehensive_response

If context answers the query sufficiently, go directly to Final Answer.

Current query: {input}
{agent_scratchpad}"""
        
        # Will be initialized per query with context
        self.react_agent = None
        self.react_executor = None
    
    def query(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Main query method with hybrid routing
        
        Args:
            user_input: User's question or request
            context: Optional additional context
            
        Returns:
            Agent response
        """
        try:
            print(f"🤖 Enhanced Agent-1 processing: '{user_input}'")
            
            # Step 1: Analyze the query
            analysis = self.query_router.analyze_query(user_input)
            print(f"📊 Analysis: {analysis['query_type']} | Location: {analysis.get('location')} | Intent: {analysis['query_intent']}")
            
            # Step 2: Route based on query type
            if analysis['query_type'] == 'conversational':
                response = self._handle_conversational_query(user_input, analysis)
            else:
                response = self._handle_data_query(user_input, analysis, context)
            
            # Step 3: Update memory
            self.memory.save_context(
                {"input": user_input},
                {"output": response}
            )
            
            return response
            
        except Exception as e:
            error_msg = f"I apologize, I encountered an error: {str(e)}. Please try again."
            print(f"❌ Error in enhanced agent: {e}")
            return error_msg
    
    def _handle_conversational_query(self, user_input: str, analysis: Dict[str, Any]) -> str:
        """Handle conversational queries with simple LLM"""
        
        try:
            # Get conversation history
            history = self.memory.chat_memory.messages[-10:] if self.memory.chat_memory.messages else []
            
            # Create conversational prompt
            conversation_prompt = f"""You are a friendly assistant for Bangalore city information.

Previous conversation:
{self._format_conversation_history(history)}

User: {user_input}

Respond naturally and helpfully. Keep it conversational and brief."""
            
            # Get response from conversation LLM
            result = self.conversation_llm.invoke(conversation_prompt)
            response = result.content if hasattr(result, 'content') else str(result)
            
            print(f"💬 Conversational response generated")
            return response
            
        except Exception as e:
            return f"Hello! I'm here to help with Bangalore city information. How can I assist you today?"
    
    def _handle_data_query(self, user_input: str, analysis: Dict[str, Any], context: Optional[Dict[str, Any]]) -> str:
        """Handle data queries with simplified context from location documents"""
        
        try:
            # Step 1: Get location context from Agent-2's processed documents
            enriched_context = self.context_fetcher.get_enriched_context(analysis)
            
            # Step 2: Prepare context - simply use the full location document text
            context_text = ""
            if enriched_context['has_context']:
                context_text = enriched_context['context_text']
                print(f"📋 Using context from: {', '.join(enriched_context['sources'])}")
            else:
                context_text = "No specific local context available. Use tools to get current information."
                print(f"🔍 No local context found, will use tools")
            
            # Step 3: Create enhanced ReAct agent with context
            print(context_text)
            self._create_enhanced_react_agent(context_text)

            
            # Step 4: Process query with enriched agent
            corrected_query = analysis.get('corrected_query', user_input)
            
            # Add location context to the query if available
            if analysis.get('location') and enriched_context['has_context']:
                enhanced_query = f"{corrected_query}\n\nNote: Focus on {analysis['location']} area specifically."
            else:
                enhanced_query = corrected_query
            
            # Check if ReAct agent was created successfully
            if self.react_executor is None:
                print("⚠️ ReAct agent not available, using LLM fallback")
                # Use basic LLM response with context
                if enriched_context['has_context']:
                    fallback_prompt = f"""Based on the following local information about Bangalore, please answer this question:

QUESTION: {enhanced_query}

LOCAL CONTEXT:
{context_text}

Please provide a helpful response based on this information."""
                else:
                    fallback_prompt = f"""Please help answer this question about Bangalore: {enhanced_query}"""
                
                result = self.react_llm.invoke(fallback_prompt)
                response = result.content if hasattr(result, 'content') else str(result)
                print(f"🔄 LLM fallback response provided")
                return response
            
            # Execute enhanced ReAct agent
            result = self.react_executor.invoke({
                "input": enhanced_query,
                "chat_history": self.memory.chat_memory.messages[-5:]  # Recent context
            })
            
            response = result.get("output", "I couldn't process your request.")
            print(f"🔧 ReAct agent completed with tools")
            
            return response
            
        except Exception as e:
            print(f"❌ Error in data query: {e}")
            # Fallback to simple response
            return f"I understand you're asking about {analysis.get('location', 'Bangalore')}. Let me help you with that, though I'm having some technical difficulties at the moment."
    
    def _create_enhanced_react_agent(self, context_text: str):
        """Create ReAct agent with location context text"""
        
        try:
            # Create the full template with context inserted
            enhanced_template = f"""You are an intelligent assistant for Bangalore city information.

IMPORTANT: You have access to recent local reports and real-time tools.

CONTEXT USAGE STRATEGY:
1. If CONTEXT is provided below, USE IT FIRST to answer the query
2. Only use tools if:
   - Context is insufficient or outdated
   - You need real-time data (current weather, live traffic)
   - User specifically asks for latest information

AVAILABLE CONTEXT:
{context_text}

Available tools: {{tools}}
Tool names: {{tool_names}}

Use this format:
Thought: Let me think about what information I need
Action: tool_name (only if context is insufficient)
Action Input: input_data
Observation: tool_result
Final Answer: comprehensive_response

If context answers the query sufficiently, go directly to Final Answer.

Current query: {{input}}
{{agent_scratchpad}}"""
            
            # Create prompt template
            from langchain.prompts import PromptTemplate
            
            prompt_template = PromptTemplate(
                input_variables=["input", "tools", "tool_names", "agent_scratchpad"],
                template=enhanced_template
            )
            
            # Create ReAct agent with enhanced prompt
            self.react_agent = create_react_agent(
                llm=self.react_llm,
                tools=AGENT_1_TOOLS,
                prompt=prompt_template
            )
            
            # Create executor
            self.react_executor = AgentExecutor(
                agent=self.react_agent,
                tools=AGENT_1_TOOLS,
                verbose=True,
                handle_parsing_errors=True,
                max_iterations=6,  # Increased from 3 to allow complex multi-step queries
                return_intermediate_steps=False
            )
            
        except Exception as e:
            print(f"❌ Error creating enhanced ReAct agent: {e}")
            # Fallback to basic agent
            self._create_basic_react_agent()
    
    def _create_basic_react_agent(self):
        """Fallback to basic ReAct agent without langchainhub dependency"""
        
        try:
            # Create a simple ReAct prompt template as fallback
            from langchain.prompts import PromptTemplate
            
            basic_template = """You are a helpful assistant for Bangalore city information.

You have access to tools to help answer questions about weather, traffic, locations, and city updates.

Available tools: {tools}
Tool names: {tool_names}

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
            
            prompt = PromptTemplate(
                input_variables=["input", "tools", "tool_names", "agent_scratchpad"],
                template=basic_template
            )
            
            self.react_agent = create_react_agent(
                llm=self.react_llm,
                tools=AGENT_1_TOOLS,
                prompt=prompt
            )
            
            self.react_executor = AgentExecutor(
                agent=self.react_agent,
                tools=AGENT_1_TOOLS,
                verbose=True,
                handle_parsing_errors=True,
                max_iterations=6  # Increased from 3 to allow complex multi-step queries
            )
            
        except Exception as e:
            print(f"❌ Error creating basic ReAct agent: {e}")
            # Last resort: set executor to None and handle in data query
            self.react_executor = None
    
    def _format_conversation_history(self, messages: List) -> str:
        """Format conversation history for context"""
        
        formatted_history = []
        for msg in messages[-6:]:  # Last 6 messages
            if hasattr(msg, 'content'):
                role = "Human" if msg.__class__.__name__ == "HumanMessage" else "Assistant"
                formatted_history.append(f"{role}: {msg.content}")
        
        return "\n".join(formatted_history) if formatted_history else "No previous conversation"
    
    def get_analysis_stats(self) -> Dict[str, Any]:
        """Get statistics about query analysis and routing"""
        
        return {
            "agent_type": "Enhanced Hybrid Agent-1",
            "features": [
                "Intelligent query routing",
                "Location extraction & spell correction", 
                "Context enrichment from Agent-2",
                "Smart tool usage optimization"
            ],
            "components": {
                "query_router": "Active",
                "context_fetcher": "Active", 
                "conversation_llm": "Active",
                "react_agent": "Active"
            },
            "memory_size": len(self.memory.chat_memory.messages),
            "timestamp": datetime.now().isoformat()
        }
    
    def reset_conversation(self):
        """Reset conversation memory"""
        self.memory.clear()
        print("🔄 Conversation memory reset")
    
    def test_hybrid_routing(self):
        """Test the hybrid routing with sample queries"""
        
        test_queries = [
            "Hello, how are you?",
            "What's the weather in Koramangala?",
            "Find restaurants near indiranagar", 
            "How's the trafic in koramanagla?",
            "Thanks for your help!",
            "What's happening in Electronic City?"
        ]
        
        print("🧪 Testing Hybrid Routing")
        print("=" * 50)
        
        for query in test_queries:
            print(f"\nQuery: '{query}'")
            analysis = self.query_router.analyze_query(query)
            print(f"  Route: {analysis['query_type']}")
            print(f"  Location: {analysis.get('location', 'None')}")
            print(f"  Corrected: '{analysis['corrected_query']}'")
            print(f"  Tools needed: {analysis['needs_tools']}")

# Initialize the enhanced agent
enhanced_query_agent = EnhancedCityQueryAgent()

# Example usage
def test_enhanced_agent():
    """Test the enhanced agent with sample queries"""
    
    agent = enhanced_query_agent
    
    print("🚀 Testing Enhanced Agent-1")
    print("=" * 40)
    
    test_queries = [
        "Hi there!",
        "What's the weather like in Bangalore today?",
        "Find good restaurants near Koramangala"
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        response = agent.query(query)
        print(f"🤖 Response: {response[:100]}...")
        print("-" * 30)

if __name__ == "__main__":
    test_enhanced_agent() 