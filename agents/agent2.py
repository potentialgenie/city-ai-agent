from typing import Dict, Any, List, Optional
from langchain.agents import create_react_agent, AgentExecutor
from langchain.memory import ConversationBufferMemory
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from datetime import datetime
import json

from tools.city_tools import AGENT_2_TOOLS
from vector_db.vector_store import CityVectorStore
from config import Config

class DataProcessingAgent:
    """
    Agent-2: Data Processing Agent
    
    This agent processes incoming data by:
    - Performing factual verification using news sources
    - Segregating data based on location
    - Summarizing and structuring data
    - Determining data credibility and reliability
    """
    
    def __init__(self):
        # Initialize Gemini 2.0 Flash LLM
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=Config.GOOGLE_API_KEY,
            temperature=0.1,  # Lower temperature for more factual processing
            max_tokens=1500
        )
        
        # Initialize memory for processing context
        self.memory = ConversationBufferMemory(
            memory_key="processing_history",
            return_messages=True
        )
        
        # Initialize vector store for processed data
        self.vector_store = CityVectorStore()
        
        # System prompt for data processing
        self.system_prompt = """You are a data processing and fact-checking agent for Bangalore city information.
Your role is to:

1. FACT-CHECK: Verify incoming data against credible news sources
2. LOCATION SEGREGATION: Identify and categorize data by specific Bangalore locations
3. SUMMARIZATION: Create clear, structured summaries of verified information
4. CREDIBILITY ASSESSMENT: Evaluate the reliability and trustworthiness of data
5. DATA STRUCTURING: Organize data into standardized formats

Guidelines:
- Always fact-check claims against multiple news sources
- Be critical and thorough in verification
- Clearly distinguish between verified, partially verified, and unverified information
- Segregate data by specific Bangalore areas (Koramangala, Whitefield, etc.)
- Provide confidence scores for your assessments
- Flag potential misinformation or unreliable content
- Structure output in a consistent, machine-readable format

You are processing data that will be stored in the city's knowledge base, so accuracy is paramount.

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
        prompt_template = PromptTemplate(
            input_variables=["tools", "tool_names", "input", "agent_scratchpad"],
            template=self.system_prompt
        )
        
        # Create the ReAct agent
        agent = create_react_agent(
            llm=self.llm,
            tools=AGENT_2_TOOLS,
            prompt=prompt_template
        )
        
        # Initialize the agent executor
        self.agent = AgentExecutor(
            agent=agent,
            tools=AGENT_2_TOOLS,
            verbose=True,
            max_iterations=7,
            handle_parsing_errors=True
        )
        
        # Define Bangalore locations for segregation
        self.bangalore_locations = [
            "Koramangala", "Indiranagar", "Whitefield", "Electronic City",
            "Jayanagar", "Banashankari", "HSR Layout", "Marathahalli",
            "Hebbal", "Silk Board", "BTM Layout", "JP Nagar", "Rajajinagar",
            "Malleswaram", "Frazer Town", "Ulsoor", "Cunningham Road",
            "MG Road", "Brigade Road", "Commercial Street", "Chickpet",
            "Majestic", "City Railway Station", "Kempegowda International Airport"
        ]
    
    def process_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main method to process incoming data
        
        Args:
            raw_data: Raw data from the service (social media posts, reports, etc.)
        
        Returns:
            Processed and verified data with metadata
        """
        try:
            # Extract key information from raw data
            content = self._extract_content(raw_data)
            location_info = self._extract_location(raw_data)
            
            # Step 1: Fact-checking
            fact_check_result = self._fact_check_data(content, location_info)
            
            # Step 2: Location segregation
            location_analysis = self._analyze_location(raw_data, location_info)
            
            # Step 3: Content summarization and structuring
            structured_data = self._structure_data(raw_data, fact_check_result, location_analysis)
            
            # Step 4: Final processing decision
            processing_result = self._make_processing_decision(structured_data)
            
            return processing_result
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "raw_data": raw_data,
                "agent": "Agent-2 (Data Processing)"
            }
    
    def _extract_content(self, raw_data: Dict[str, Any]) -> str:
        """Extract textual content from raw data"""
        content_fields = ['text', 'content', 'description', 'title', 'summary']
        
        for field in content_fields:
            if field in raw_data and raw_data[field]:
                return str(raw_data[field])
        
        # Fallback: convert entire data to string
        return json.dumps(raw_data)
    
    def _extract_location(self, raw_data: Dict[str, Any]) -> str:
        """Extract location information from raw data"""
        location_fields = ['location', 'area', 'place', 'coordinates']
        
        for field in location_fields:
            if field in raw_data and raw_data[field]:
                if field == 'coordinates' and isinstance(raw_data[field], dict):
                    # Convert coordinates to location name if possible
                    return f"lat:{raw_data[field].get('lat', '')},lng:{raw_data[field].get('lng', '')}"
                return str(raw_data[field])
        
        return "Bangalore"  # Default location
    
    def _fact_check_data(self, content: str, location: str) -> Dict[str, Any]:
        """Perform comprehensive fact-checking"""
        try:
            fact_check_prompt = f"""
            Please fact-check the following information about {location}:
            
            Content: {content}
            
            Use your tools to:
            1. Search for related news articles
            2. Verify the claims against credible sources
            3. Check for any contradictory information
            4. Assess the overall credibility
            
            Provide a detailed fact-check report.
            """
            
            result = self.agent.invoke({"input": fact_check_prompt})
            fact_check_response = result.get("output", str(result))
            
            return {
                "fact_check_response": fact_check_response,
                "timestamp": datetime.now().isoformat(),
                "tools_used": ["news_search", "fact_check", "social_media_verification"]
            }
            
        except Exception as e:
            return {
                "fact_check_response": f"Error in fact-checking: {str(e)}",
                "timestamp": datetime.now().isoformat(),
                "error": True
            }
    
    def _analyze_location(self, raw_data: Dict[str, Any], location_info: str) -> Dict[str, Any]:
        """Analyze and segregate data by location"""
        try:
            location_prompt = f"""
            Analyze the location information for this data:
            
            Raw Data: {json.dumps(raw_data, indent=2)}
            Location Info: {location_info}
            
            Please:
            1. Identify specific Bangalore areas mentioned
            2. Determine the primary location this data relates to
            3. Assess location accuracy and specificity
            4. Check if coordinates match the claimed location
            
            Provide a structured location analysis.
            """
            
            result = self.agent.invoke({"input": location_prompt})
            location_response = result.get("output", str(result))
            
            # Identify specific Bangalore locations mentioned
            mentioned_locations = []
            for location in self.bangalore_locations:
                if location.lower() in (location_info.lower() + " " + self._extract_content(raw_data).lower()):
                    mentioned_locations.append(location)
            
            return {
                "location_analysis": location_response,
                "primary_location": self._determine_primary_location(mentioned_locations, location_info),
                "mentioned_locations": mentioned_locations,
                "location_specificity": "high" if mentioned_locations else "low",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "location_analysis": f"Error in location analysis: {str(e)}",
                "primary_location": "Bangalore",
                "mentioned_locations": [],
                "location_specificity": "unknown",
                "error": True
            }
    
    def _determine_primary_location(self, mentioned_locations: List[str], location_info: str) -> str:
        """Determine the primary location from analysis"""
        if mentioned_locations:
            return mentioned_locations[0]  # First mentioned location
        elif "bangalore" in location_info.lower() or "bengaluru" in location_info.lower():
            return "Bangalore"
        else:
            return "Unknown"
    
    def _structure_data(self, raw_data: Dict[str, Any], fact_check: Dict[str, Any], location_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Structure the processed data into a standardized format"""
        try:
            structuring_prompt = f"""
            Structure and summarize the following processed data:
            
            Original Data: {json.dumps(raw_data, indent=2)}
            Fact Check Results: {json.dumps(fact_check, indent=2)}
            Location Analysis: {json.dumps(location_analysis, indent=2)}
            
            Create a structured summary that includes:
            1. Main topic/category
            2. Key facts (verified/unverified)
            3. Location details
            4. Credibility assessment
            5. Recommended actions
            
            Format as a clear, structured response.
            """
            
            result = self.agent.invoke({"input": structuring_prompt})
            structured_response = result.get("output", str(result))
            
            return {
                "structured_summary": structured_response,
                "data_category": self._categorize_data(raw_data),
                "credibility_score": self._calculate_credibility_score(fact_check),
                "processing_timestamp": datetime.now().isoformat(),
                "original_data": raw_data,
                "fact_check_results": fact_check,
                "location_results": location_analysis
            }
            
        except Exception as e:
            return {
                "structured_summary": f"Error in structuring: {str(e)}",
                "data_category": "unknown",
                "credibility_score": 0.0,
                "error": True
            }
    
    def _categorize_data(self, raw_data: Dict[str, Any]) -> str:
        """Categorize the type of data"""
        content = self._extract_content(raw_data).lower()
        
        if any(word in content for word in ['traffic', 'jam', 'road', 'accident']):
            return "traffic"
        elif any(word in content for word in ['weather', 'rain', 'temperature', 'storm']):
            return "weather"
        elif any(word in content for word in ['metro', 'bus', 'transport', 'bmtc']):
            return "transportation"
        elif any(word in content for word in ['civic', 'complaint', 'pothole', 'garbage']):
            return "civic_issues"
        elif any(word in content for word in ['event', 'festival', 'celebration', 'concert']):
            return "events"
        else:
            return "general"
    
    def _calculate_credibility_score(self, fact_check: Dict[str, Any]) -> float:
        """Calculate a credibility score based on fact-checking results"""
        if fact_check.get("error"):
            return 0.0
        
        # Simple credibility scoring based on fact-check response
        fact_check_text = fact_check.get("fact_check_response", "").lower()
        
        if "verified" in fact_check_text or "confirmed" in fact_check_text:
            return 0.9
        elif "partially verified" in fact_check_text:
            return 0.6
        elif "disputed" in fact_check_text or "false" in fact_check_text:
            return 0.2
        else:
            return 0.5  # Neutral/uncertain
    
    def _make_processing_decision(self, structured_data: Dict[str, Any]) -> Dict[str, Any]:
        """Make final decision on whether to accept, reject, or flag the data"""
        credibility_score = structured_data.get("credibility_score", 0.0)
        
        if credibility_score >= 0.7:
            decision = "accept"
            action = "store_in_knowledge_base"
        elif credibility_score >= 0.4:
            decision = "flag_for_review"
            action = "human_review_required"
        else:
            decision = "reject"
            action = "discard_data"
        
        # Store accepted data in vector database
        if decision == "accept":
            self._store_in_vector_db(structured_data)
        
        return {
            "status": "processed",
            "decision": decision,
            "action": action,
            "credibility_score": credibility_score,
            "processed_data": structured_data,
            "agent": "Agent-2 (Data Processing)",
            "processing_timestamp": datetime.now().isoformat()
        }
    
    def _store_in_vector_db(self, structured_data: Dict[str, Any]) -> bool:
        """Store processed data in the vector database"""
        try:
            # Prepare data for vector storage
            vector_data = {
                "id": f"processed_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "content": structured_data.get("structured_summary", ""),
                "category": structured_data.get("data_category", "general"),
                "location": structured_data.get("location_results", {}).get("primary_location", "Bangalore"),
                "credibility_score": structured_data.get("credibility_score", 0.0),
                "timestamp": structured_data.get("processing_timestamp", datetime.now().isoformat()),
                "original_data": structured_data.get("original_data", {}),
                "fact_checked": True
            }
            
            success = self.vector_store.add_data(vector_data)
            return success
            
        except Exception as e:
            print(f"Error storing in vector database: {e}")
            return False
    
    def batch_process(self, data_batch: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process multiple data items in batch"""
        results = []
        
        for item in data_batch:
            result = self.process_data(item)
            results.append(result)
        
        return results
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get statistics about data processing"""
        vector_stats = self.vector_store.get_stats()
        
        return {
            "vector_db_stats": vector_stats,
            "agent": "Agent-2 (Data Processing)",
            "timestamp": datetime.now().isoformat()
        }

# Create a global instance for easy import
data_processing_agent = DataProcessingAgent() 