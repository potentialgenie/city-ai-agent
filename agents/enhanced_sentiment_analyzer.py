#!/usr/bin/env python3
"""
Enhanced Sentiment Analyzer with Mood Detection and Emoji Generation
Uses Google Gemini to analyze sentiment, detect moods, and generate appropriate emojis
"""

from typing import Dict, Any, List, Optional, Tuple
import json
from datetime import datetime
import emoji
import random

class EnhancedSentimentAnalyzer:
    """
    Enhanced sentiment analyzer with mood detection and emoji generation
    """
    
    def __init__(self, llm_agent):
        """
        Initialize with the LLM agent
        
        Args:
            llm_agent: The LangChain agent for LLM interactions
        """
        self.llm_agent = llm_agent
        
        # Define mood categories with their associated emojis
        self.mood_emoji_mapping = {
            # Positive moods
            "joyful": ["😊", "😄", "😃", "😁", "🤗"],
            "excited": ["🤩", "😍", "🥳", "🎉", "✨"],
            "grateful": ["🙏", "💝", "💖", "💕", "💗"],
            "optimistic": ["😌", "😇", "🌟", "💫", "⭐"],
            "proud": ["😎", "🏆", "💪", "🔥", "💯"],
            "relieved": ["😌", "😮‍💨", "💆‍♂️", "🧘‍♀️", "☺️"],
            "inspired": ["💡", "🚀", "💭", "🎯", "💫"],
            "peaceful": ["😌", "🧘‍♀️", "🌸", "🍃", "☮️"],
            
            # Negative moods
            "frustrated": ["😤", "😫", "😩", "😖", "😣"],
            "angry": ["😠", "😡", "🤬", "💢", "😤"],
            "sad": ["😢", "😭", "😔", "😞", "💔"],
            "worried": ["😟", "😰", "😨", "😧", "😦"],
            "disappointed": ["😞", "😔", "😕", "😒", "😑"],
            "confused": ["😕", "🤔", "😵‍💫", "😶", "😐"],
            "anxious": ["😰", "😨", "😧", "😦", "😱"],
            "exhausted": ["😴", "😪", "😵", "🥱", "😮‍💨"],
            
            # Neutral moods
            "curious": ["🤔", "🧐", "🤨", "🤓", "👀"],
            "surprised": ["😲", "😯", "😳", "🤭", "😱"],
            "indifferent": ["😐", "😑", "😶", "🤷‍♂️", "🤷‍♀️"],
            "focused": ["🤓", "🧐", "👁️", "🎯", "💪"],
            "calm": ["😌", "🧘‍♀️", "🍃", "🌸", "☺️"]
        }
        
        # Sentiment to mood mapping for fallback
        self.sentiment_mood_fallback = {
            "positive": ["joyful", "excited", "grateful", "optimistic", "proud"],
            "negative": ["frustrated", "angry", "sad", "worried", "disappointed"],
            "neutral": ["curious", "surprised", "indifferent", "focused", "calm"]
        }
    
    def analyze_sentiment_with_mood_and_emoji(self, text: str, location: str = None) -> Dict[str, Any]:
        """
        Comprehensive sentiment analysis with mood detection and emoji generation
        """
        try:
            # Enhanced prompt for mood detection
            location_context = f" in {location}" if location else " in Bangalore"
            
            prompt = f"""
Analyze the sentiment, mood, and extract the primary location from this text about Bangalore{location_context}. Consider the local context and cultural nuances.

Text: "{text}"

Provide a comprehensive analysis in this EXACT JSON format:
{{
    "sentiment": "positive/negative/neutral",
    "confidence_score": 0.85,
    "mood": "specific_mood_name",
    "mood_confidence": 0.80,
    "emotions": ["emotion1", "emotion2"],
    "reasoning": "Brief explanation of sentiment and mood",
    "key_indicators": ["specific words or phrases"],
    "context": "What this text is about (traffic, weather, events, etc.)",
    "urgency_level": "low/medium/high",
    "actionable": true/false,
    "local_relevance": "How relevant this is to Bangalore",
    "extracted_location": "specific_location_name_or_null"
}}

LOCATION EXTRACTION RULES:
- Extract the main location where the event/incident is happening
- Focus on specific areas, neighborhoods, or landmarks in Bangalore/Karnataka
- If multiple locations are mentioned, choose the most relevant one
- Return specific location name (e.g., "Koramangala", "Indiranagar", "Vidhana Soudha")
- If no specific location is found, return "None"
- Examples: "Traffic jam in Koramangala" → "Koramangala", "National politics" → "None"

Choose the mood from these options:
POSITIVE: joyful, excited, grateful, optimistic, proud, relieved, inspired, peaceful
NEGATIVE: frustrated, angry, sad, worried, disappointed, confused, anxious, exhausted  
NEUTRAL: curious, surprised, indifferent, focused, calm

Response:"""
            
            result = self.llm_agent.invoke({"input": prompt})
            response_text = result.get("output", "{}")
            
            try:
                analysis = json.loads(response_text)
            except json.JSONDecodeError:
                return self._create_fallback_analysis(text, response_text)
            
            # Validate and enhance the analysis
            analysis = self._validate_enhanced_analysis(analysis)
            
            # Generate emoji based on mood
            emoji_data = self._generate_emoji_for_mood(analysis.get("mood", "indifferent"))
            analysis["emoji"] = emoji_data["emoji"]
            analysis["emoji_unicode"] = emoji_data["unicode"]
            analysis["emoji_name"] = emoji_data["name"]
            
            # Add metadata
            analysis["method"] = "enhanced_mood_analysis"
            analysis["location"] = location
            analysis["timestamp"] = datetime.now().isoformat()
            
            return analysis
            
        except Exception as e:
            return self._create_fallback_analysis(text, str(e))
    
    def analyze_batch_with_mood_and_emoji(self, texts: List[str], locations: List[str] = None) -> List[Dict[str, Any]]:
        """
        Batch analysis with mood detection and emoji generation
        """
        if not texts:
            return []
        
        if locations is None:
            locations = [None] * len(texts)
        
        # Format texts for batch processing
        formatted_texts = ""
        for i, (text, location) in enumerate(zip(texts, locations), 1):
            loc_context = f" in {location}" if location else " in Bangalore"
            formatted_texts += f"{i}. \"{text}\" (Location: {location or 'Bangalore'})\n"
        
        prompt = f"""
Analyze the sentiment and mood of these {len(texts)} texts about Bangalore. For each text, provide sentiment, mood, and reasoning.

Texts:
{formatted_texts}

For each text, respond in this format:
1. sentiment: positive, mood: joyful, reasoning: expresses happiness about good weather
2. sentiment: negative, mood: frustrated, reasoning: complains about traffic delays
3. sentiment: neutral, mood: curious, reasoning: asks for information

Available moods:
POSITIVE: joyful, excited, grateful, optimistic, proud, relieved, inspired, peaceful
NEGATIVE: frustrated, angry, sad, worried, disappointed, confused, anxious, exhausted
NEUTRAL: curious, surprised, indifferent, focused, calm

Response:"""
        
        try:
            result = self.llm_agent.invoke({"input": prompt})
            response_text = result.get("output", "")
            
            # Parse batch response
            batch_results = self._parse_enhanced_batch_response(response_text, texts, locations)
            
            # Add emojis and metadata
            for analysis in batch_results:
                emoji_data = self._generate_emoji_for_mood(analysis.get("mood", "indifferent"))
                analysis["emoji"] = emoji_data["emoji"]
                analysis["emoji_unicode"] = emoji_data["unicode"]
                analysis["emoji_name"] = emoji_data["name"]
                analysis["method"] = "enhanced_batch_analysis"
                analysis["timestamp"] = datetime.now().isoformat()
            
            return batch_results
            
        except Exception as e:
            # Return fallback for all texts
            return [self._create_fallback_analysis(text, str(e)) for text in texts]
    
    def _generate_emoji_for_mood(self, mood: str) -> Dict[str, str]:
        """
        Generate appropriate emoji for the detected mood
        """
        mood_lower = mood.lower()
        
        # Check if mood exists in our mapping
        if mood_lower in self.mood_emoji_mapping:
            emoji_list = self.mood_emoji_mapping[mood_lower]
            selected_emoji = random.choice(emoji_list)
        else:
            # Fallback based on sentiment
            if any(pos_mood in mood_lower for pos_mood in ["joy", "excit", "grat", "optim", "proud", "reliev", "inspir", "peace"]):
                selected_emoji = random.choice(self.mood_emoji_mapping["joyful"])
            elif any(neg_mood in mood_lower for neg_mood in ["frust", "angry", "sad", "worri", "disapp", "confus", "anxi", "exhaust"]):
                selected_emoji = random.choice(self.mood_emoji_mapping["frustrated"])
            else:
                selected_emoji = random.choice(self.mood_emoji_mapping["curious"])
        
        # Get emoji details
        emoji_name = emoji.emoji_count(selected_emoji)
        unicode_hex = selected_emoji.encode('unicode_escape').decode('ascii')
        
        return {
            "emoji": selected_emoji,
            "unicode": unicode_hex,
            "name": f"mood_{mood_lower}"
        }
    
    def _validate_enhanced_analysis(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and clean enhanced analysis response"""
        # Ensure required fields exist
        required_fields = {
            "sentiment": "neutral",
            "confidence_score": 0.5,
            "mood": "indifferent",
            "mood_confidence": 0.5,
            "emotions": [],
            "reasoning": "Unable to determine sentiment and mood",
            "key_indicators": [],
            "context": "general",
            "urgency_level": "low",
            "actionable": False,
            "local_relevance": "general",
            "extracted_location": "None"
        }
        
        for field, default in required_fields.items():
            if field not in analysis:
                analysis[field] = default
        
        # Validate sentiment value
        if analysis["sentiment"] not in ["positive", "negative", "neutral"]:
            analysis["sentiment"] = "neutral"
        
        # Validate mood and assign fallback if needed
        valid_moods = list(self.mood_emoji_mapping.keys())
        if analysis["mood"] not in valid_moods:
            # Assign mood based on sentiment
            sentiment = analysis["sentiment"]
            fallback_moods = self.sentiment_mood_fallback.get(sentiment, ["indifferent"])
            analysis["mood"] = random.choice(fallback_moods)
        
        # Validate confidence scores
        for score_field in ["confidence_score", "mood_confidence"]:
            try:
                score = float(analysis[score_field])
                analysis[score_field] = max(0.0, min(1.0, score))
            except (ValueError, TypeError):
                analysis[score_field] = 0.5
        
        return analysis
    
    def _create_fallback_analysis(self, text: str, error_info: str) -> Dict[str, Any]:
        """Create fallback analysis when LLM fails"""
        # Simple keyword-based fallback
        positive_words = ["good", "great", "amazing", "love", "best", "excellent", "wonderful", "happy"]
        negative_words = ["bad", "terrible", "problem", "issue", "delayed", "stuck", "awful", "angry"]
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            sentiment = "positive"
            mood = random.choice(self.sentiment_mood_fallback["positive"])
        elif negative_count > positive_count:
            sentiment = "negative"
            mood = random.choice(self.sentiment_mood_fallback["negative"])
        else:
            sentiment = "neutral"
            mood = random.choice(self.sentiment_mood_fallback["neutral"])
        
        # Generate emoji for fallback
        emoji_data = self._generate_emoji_for_mood(mood)
        
        return {
            "sentiment": sentiment,
            "confidence_score": 0.3,
            "mood": mood,
            "mood_confidence": 0.3,
            "emotions": [],
            "reasoning": "Fallback analysis based on keyword detection",
            "key_indicators": [],
            "context": "general",
            "urgency_level": "low",
            "actionable": False,
            "local_relevance": "general",
            "extracted_location": "None",
            "emoji": emoji_data["emoji"],
            "emoji_unicode": emoji_data["unicode"],
            "emoji_name": emoji_data["name"],
            "method": "fallback_keyword_analysis",
            "error": error_info,
            "timestamp": datetime.now().isoformat()
        }
    
    def _parse_enhanced_batch_response(self, response_text: str, original_texts: List[str], locations: List[str]) -> List[Dict[str, Any]]:
        """Parse enhanced batch analysis response"""
        results = []
        lines = response_text.strip().split('\n')
        
        for i, line in enumerate(lines):
            if i >= len(original_texts):
                break
                
            # Extract sentiment, mood, and reason from line
            if 'sentiment:' in line.lower() and 'mood:' in line.lower():
                try:
                    # Parse sentiment
                    sentiment_part = line.split('sentiment:')[1].split(',')[0].strip()
                    
                    # Parse mood
                    mood_part = line.split('mood:')[1].split(',')[0].strip()
                    
                    # Parse reasoning
                    reason_part = line.split('reasoning:')[1].strip() if 'reasoning:' in line else "No reason provided"
                    
                    # Generate emoji
                    emoji_data = self._generate_emoji_for_mood(mood_part)
                    
                    results.append({
                        "sentiment": sentiment_part.lower(),
                        "mood": mood_part.lower(),
                        "mood_confidence": 0.7,
                        "reasoning": reason_part,
                        "confidence_score": 0.7,
                        "emotions": [],
                        "key_indicators": [],
                        "context": "general",
                        "urgency_level": "low",
                        "actionable": False,
                        "local_relevance": "general",
                        "emoji": emoji_data["emoji"],
                        "emoji_unicode": emoji_data["unicode"],
                        "emoji_name": emoji_data["name"],
                        "text": original_texts[i],
                        "location": locations[i] if i < len(locations) else None
                    })
                except:
                    results.append(self._create_fallback_analysis(original_texts[i], "Parse error"))
            else:
                results.append(self._create_fallback_analysis(original_texts[i], "Invalid format"))
        
        # Fill remaining if needed
        while len(results) < len(original_texts):
            results.append(self._create_fallback_analysis(original_texts[len(results)], "Missing analysis"))
        
        return results
    
    def get_mood_statistics(self, analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate statistics from mood analyses"""
        if not analyses:
            return {}
        
        mood_counts = {}
        sentiment_counts = {}
        emoji_counts = {}
        
        for analysis in analyses:
            # Count moods
            mood = analysis.get("mood", "unknown")
            mood_counts[mood] = mood_counts.get(mood, 0) + 1
            
            # Count sentiments
            sentiment = analysis.get("sentiment", "unknown")
            sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
            
            # Count emojis
            emoji_char = analysis.get("emoji", "❓")
            emoji_counts[emoji_char] = emoji_counts.get(emoji_char, 0) + 1
        
        return {
            "total_analyses": len(analyses),
            "mood_distribution": mood_counts,
            "sentiment_distribution": sentiment_counts,
            "emoji_distribution": emoji_counts,
            "most_common_mood": max(mood_counts.items(), key=lambda x: x[1])[0] if mood_counts else "unknown",
            "most_common_sentiment": max(sentiment_counts.items(), key=lambda x: x[1])[0] if sentiment_counts else "unknown",
            "most_common_emoji": max(emoji_counts.items(), key=lambda x: x[1])[0] if emoji_counts else "❓"
        } 