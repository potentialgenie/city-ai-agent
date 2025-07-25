#!/usr/bin/env python3
"""
Context Fetcher for Hybrid Agent Architecture
Simply reads entire location documents from Agent-2's processed data
"""

from typing import Dict, Any, Optional
from datetime import datetime
from location_docs.document_manager import LocationDocumentManager

class ContextFetcher:
    """
    Simple context fetcher that reads entire location documents
    No vector search - just append the full location document as context
    """
    
    def __init__(self):
        """Initialize context fetcher with location document manager"""
        self.location_manager = LocationDocumentManager()
    
    def get_enriched_context(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get context by reading the entire location document
        
        Args:
            analysis: Query analysis from QueryRouter
            
        Returns:
            Dictionary with location context information
        """
        try:
            location = analysis.get('location')
            
            # Simple structure
            context = {
                "has_context": False,
                "location": location,
                "context_text": "",
                "sources": []
            }
            
            # If no location, no context
            if not location:
                return context
            
            # Check if location has data
            if not self.location_manager.has_location_data(location):
                context["context_text"] = f"No recent information available for {location}."
                return context
            
            # Get the entire location document as text
            location_text = self.location_manager.get_location_context_text(location)
            
            if location_text:
                context["has_context"] = True
                context["context_text"] = location_text
                context["sources"] = [f"Location document: {location}"]
            
            return context
            
        except Exception as e:
            return {
                "has_context": False,
                "location": analysis.get('location'),
                "context_text": f"Error retrieving context: {str(e)}",
                "sources": [],
                "error": str(e)
            }
    
if __name__ == "__main__":
    test_simple_context_fetcher() 