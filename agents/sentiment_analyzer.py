#!/usr/bin/env python3
"""
LLM-Based Sentiment Analyzer for Agent-2
Uses Google Gemini to analyze sentiment of social media posts and tweets
"""

from typing import Dict, Any, List
import json
from datetime import datetime

class LLMSentimentAnalyzer:
    """
    Handles sentiment analysis using Gemini LLM
    Provides multiple approaches for different use cases
    """
    
    def __init__(self, llm_agent):
        """
        Initialize with the Agent-2's LLM agent
        
        Args:
            llm_agent: The LangChain agent from Agent-2
        """
        self.llm_agent = llm_agent
    
    def analyze_sentiment_simple(self, text: str) -> Dict[str, Any]:
        """
        APPROACH 1: Simple sentiment analysis
        Returns basic positive/negative/neutral classification
        """
        prompt = f"""
Analyze the sentiment of this text and respond with ONLY one word:

Text: "{text}"

Your response should be exactly one of these words:
- positive
- negative  
- neutral

Response:"""
        
        try:
            result = self.llm_agent.invoke({"input": prompt})
            sentiment = result.get("output", "neutral").strip().lower()
            
            # Ensure valid response
            if sentiment not in ["positive", "negative", "neutral"]:
                sentiment = "neutral"
                
            return {
                "sentiment": sentiment,
                "confidence": "high",
                "method": "simple_classification",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "sentiment": "neutral",
                "confidence": "low", 
                "method": "simple_classification",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def analyze_sentiment_detailed(self, text: str) -> Dict[str, Any]:
        """
        APPROACH 2: Detailed sentiment analysis with reasoning
        Returns sentiment with explanation and confidence score
        """
        prompt = f"""
Analyze the sentiment of this social media post about Bangalore and provide a detailed analysis:

Text: "{text}"

Please respond in this EXACT JSON format:
{{
    "sentiment": "positive/negative/neutral",
    "confidence_score": 0.85,
    "emotions": ["concerned", "frustrated"],
    "reasoning": "Brief explanation of why you classified it this way",
    "key_indicators": ["specific words or phrases that influenced the sentiment"],
    "context": "What this post is about (traffic, weather, events, etc.)"
}}

Response:"""
        
        try:
            result = self.llm_agent.invoke({"input": prompt})
            response_text = result.get("output", "{}")
            
            # Try to parse JSON response
            try:
                analysis = json.loads(response_text)
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                return self._create_fallback_analysis(text, response_text)
            
            # Validate and clean the response
            analysis = self._validate_detailed_analysis(analysis)
            analysis["method"] = "detailed_analysis"
            analysis["timestamp"] = datetime.now().isoformat()
            
            return analysis
            
        except Exception as e:
            return self._create_fallback_analysis(text, str(e))
    
    def analyze_batch_sentiments(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        APPROACH 3: Batch sentiment analysis
        Analyze multiple texts at once for efficiency
        """
        if not texts:
            return []
        
        # Format texts for batch processing
        formatted_texts = ""
        for i, text in enumerate(texts, 1):
            formatted_texts += f"{i}. \"{text}\"\n"
        
        prompt = f"""
Analyze the sentiment of these {len(texts)} social media posts about Bangalore.
For each post, respond with sentiment (positive/negative/neutral) and a brief reason.

Posts:
{formatted_texts}

Respond in this EXACT format:
1. sentiment: positive, reason: mentions good food and ambiance
2. sentiment: negative, reason: complains about traffic delays
3. sentiment: neutral, reason: just sharing factual information

Response:"""
        
        try:
            result = self.llm_agent.invoke({"input": prompt})
            response_text = result.get("output", "")
            
            # Parse batch response
            batch_results = self._parse_batch_response(response_text, texts)
            
            for analysis in batch_results:
                analysis["method"] = "batch_analysis"
                analysis["timestamp"] = datetime.now().isoformat()
            
            return batch_results
            
        except Exception as e:
            # Return fallback for all texts 
            return [self._create_simple_fallback(text) for text in texts]
    
    def analyze_sentiment_with_location_context(self, text: str, location: str = None) -> Dict[str, Any]:
        """
        APPROACH 4: Context-aware sentiment analysis
        Considers Bangalore-specific context and location
        """
        location_context = f" The post is about {location} area in Bangalore." if location else " This is about Bangalore."
        
        prompt = f"""
You are analyzing sentiment of social media posts about Bangalore city. Consider the local context, common issues, and cultural aspects.

Text: "{text}"
Context:{location_context}

Analyze this considering:
- Bangalore-specific issues (traffic, weather, IT culture, metro, civic problems)
- Local sentiment patterns (what residents typically complain about or appreciate)
- Cultural context (how people express feelings in this region)

Respond in JSON format:
{{
    "sentiment": "positive/negative/neutral",
    "confidence_score": 0.75,
    "local_context": "explanation of Bangalore-specific factors",
    "issue_type": "traffic/weather/civic/events/general",
    "urgency_level": "low/medium/high",
    "actionable": true/false
}}

Response:"""
        
        try:
            result = self.llm_agent.invoke({"input": prompt})
            response_text = result.get("output", "{}")
            
            try:
                analysis = json.loads(response_text)
            except json.JSONDecodeError:
                return self._create_fallback_analysis(text, response_text)
            
            analysis["method"] = "context_aware_analysis"
            analysis["location"] = location
            analysis["timestamp"] = datetime.now().isoformat()
            
            return analysis
            
        except Exception as e:
            return self._create_fallback_analysis(text, str(e))
    
    def _validate_detailed_analysis(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and clean detailed analysis response"""
        # Ensure required fields exist
        required_fields = {
            "sentiment": "neutral",
            "confidence_score": 0.5,
            "emotions": [],
            "reasoning": "Unable to determine sentiment",
            "key_indicators": [],
            "context": "general"
        }
        
        for field, default in required_fields.items():
            if field not in analysis:
                analysis[field] = default
        
        # Validate sentiment value
        if analysis["sentiment"] not in ["positive", "negative", "neutral"]:
            analysis["sentiment"] = "neutral"
        
        # Validate confidence score
        try:
            score = float(analysis["confidence_score"])
            analysis["confidence_score"] = max(0.0, min(1.0, score))
        except (ValueError, TypeError):
            analysis["confidence_score"] = 0.5
        
        return analysis
    
    def _create_fallback_analysis(self, text: str, error_info: str) -> Dict[str, Any]:
        """Create fallback analysis when LLM fails"""
        # Simple keyword-based fallback
        positive_words = ["good", "great", "amazing", "love", "best", "excellent", "wonderful"]
        negative_words = ["bad", "terrible", "problem", "issue", "delayed", "stuck", "awful"]
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            sentiment = "positive"
        elif negative_count > positive_count:
            sentiment = "negative"
        else:
            sentiment = "neutral"
        
        return {
            "sentiment": sentiment,
            "confidence_score": 0.3,
            "method": "fallback_keyword_analysis",
            "error": error_info,
            "timestamp": datetime.now().isoformat()
        }
    
    def _create_simple_fallback(self, text: str) -> Dict[str, Any]:
        """Simple fallback for batch processing"""
        return {
            "sentiment": "neutral",
            "confidence": "low",
            "method": "simple_fallback",
            "timestamp": datetime.now().isoformat()
        }
    
    def _parse_batch_response(self, response_text: str, original_texts: List[str]) -> List[Dict[str, Any]]:
        """Parse batch analysis response"""
        results = []
        lines = response_text.strip().split('\n')
        
        for i, line in enumerate(lines):
            if i >= len(original_texts):
                break
                
            # Extract sentiment and reason from line
            if 'sentiment:' in line.lower() and 'reason:' in line.lower():
                try:
                    parts = line.split('reason:')
                    sentiment_part = parts[0].split('sentiment:')[1].strip().rstrip(',')
                    reason = parts[1].strip() if len(parts) > 1 else "No reason provided"
                    
                    results.append({
                        "sentiment": sentiment_part.lower(),
                        "reasoning": reason,
                        "confidence": "medium",
                        "text": original_texts[i]
                    })
                except:
                    results.append(self._create_simple_fallback(original_texts[i]))
            else:
                results.append(self._create_simple_fallback(original_texts[i]))
        
        # Fill remaining if needed
        while len(results) < len(original_texts):
            results.append(self._create_simple_fallback(original_texts[len(results)]))
        
        return results 