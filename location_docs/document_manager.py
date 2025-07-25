#!/usr/bin/env python3
"""
Location Document Manager
Maintains separate documents for each Bangalore location with summaries
"""

import os
import json
from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path

class LocationDocumentManager:
    """
    Manages location-specific documents that contain summaries
    Each location has its own document with accumulated summaries
    """
    
    def __init__(self, docs_path: str = "./data/location_docs"):
        self.docs_path = Path(docs_path)
        self.docs_path.mkdir(parents=True, exist_ok=True)
        
        # Bangalore locations
        self.bangalore_locations = [
            "Koramangala", "Indiranagar", "Whitefield", "Electronic City",
            "Jayanagar", "Banashankari", "HSR Layout", "Marathahalli",
            "Hebbal", "Silk Board", "BTM Layout", "JP Nagar", "Rajajinagar",
            "Malleswaram", "Frazer Town", "Ulsoor", "Cunningham Road",
            "MG Road", "Brigade Road", "Commercial Street", "Chickpet",
            "Majestic", "City Railway Station", "Kempegowda International Airport",
            "Bangalore"  # General Bangalore
        ]
        
        # Initialize location documents if they don't exist
        self._initialize_location_docs()
    
    def _initialize_location_docs(self):
        """Initialize empty documents for each location if they don't exist"""
        for location in self.bangalore_locations:
            doc_file = self._get_doc_path(location)
            if not doc_file.exists():
                initial_doc = {
                    "location": location,
                    "created_at": datetime.now().isoformat(),
                    "last_updated": datetime.now().isoformat(),
                    "summary_count": 0,
                    "summaries": [],
                    "metadata": {
                        "total_entries": 0,
                        "categories": {},
                        "sources": {}
                    }
                }
                self._save_document(location, initial_doc)
                print(f"📄 Initialized document for {location}")
    
    def _get_doc_path(self, location: str) -> Path:
        """Get the file path for a location's document"""
        # Clean location name for filename
        clean_name = location.replace(" ", "_").replace("/", "_").lower()
        return self.docs_path / f"{clean_name}_summary.json"
    
    def _save_document(self, location: str, document: Dict[str, Any]):
        """Save a location document to disk"""
        doc_path = self._get_doc_path(location)
        try:
            with open(doc_path, 'w', encoding='utf-8') as f:
                json.dump(document, f, indent=2, ensure_ascii=False, default=str)
        except Exception as e:
            print(f"Error saving document for {location}: {e}")
    
    def _load_document(self, location: str) -> Dict[str, Any]:
        """Load a location document from disk"""
        doc_path = self._get_doc_path(location)
        try:
            with open(doc_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading document for {location}: {e}")
            # Return empty document structure
            return {
                "location": location,
                "created_at": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat(),
                "summary_count": 0,
                "summaries": [],
                "metadata": {
                    "total_entries": 0,
                    "categories": {},
                    "sources": {}
                }
            }
    
    def add_summary_to_location(self, location: str, summary_data: Dict[str, Any]) -> bool:
        """
        Add a new summary entry to a location's document
        
        Args:
            location: Location name
            summary_data: Dictionary containing summary, timestamp, metadata etc.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Load existing document
            document = self._load_document(location)
            
            # Prepare summary entry
            summary_entry = {
                "id": summary_data.get("id", f"summary_{len(document['summaries']) + 1}"),
                "summary": summary_data.get("summary", ""),
                "original_data_id": summary_data.get("original_data_id", ""),
                "timestamp": summary_data.get("timestamp", datetime.now().isoformat()),
                "category": summary_data.get("category", "general"),
                "source": summary_data.get("source", "unknown"),
                "credibility_score": summary_data.get("credibility_score", 0.0),
                "fact_checked": summary_data.get("fact_checked", False),
                "metadata": summary_data.get("metadata", {})
            }
            
            # Add to document
            document["summaries"].append(summary_entry)
            document["summary_count"] = len(document["summaries"])
            document["last_updated"] = datetime.now().isoformat()
            
            # Update metadata
            document["metadata"]["total_entries"] += 1
            
            # Update category counts
            category = summary_entry["category"]
            if category in document["metadata"]["categories"]:
                document["metadata"]["categories"][category] += 1
            else:
                document["metadata"]["categories"][category] = 1
            
            # Update source counts
            source = summary_entry["source"]
            if source in document["metadata"]["sources"]:
                document["metadata"]["sources"][source] += 1
            else:
                document["metadata"]["sources"][source] = 1
            
            # Save updated document
            self._save_document(location, document)
            
            print(f"📝 Added summary to {location} document (total: {document['summary_count']})")
            return True
            
        except Exception as e:
            print(f"Error adding summary to {location}: {e}")
            return False
    
    def get_location_document(self, location: str) -> Dict[str, Any]:
        """Get the complete document for a location"""
        return self._load_document(location)
    
    def get_recent_summaries(self, location: str, count: int = 10) -> List[Dict[str, Any]]:
        """Get recent summaries for a location"""
        document = self._load_document(location)
        summaries = document.get("summaries", [])
        
        # Sort by timestamp (most recent first)
        summaries.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        return summaries[:count]
    
    def search_summaries_by_keyword(self, location: str, keyword: str) -> List[Dict[str, Any]]:
        """Search summaries in a location document by keyword"""
        document = self._load_document(location)
        summaries = document.get("summaries", [])
        
        matching_summaries = []
        keyword_lower = keyword.lower()
        
        for summary in summaries:
            summary_text = summary.get("summary", "").lower()
            if keyword_lower in summary_text:
                matching_summaries.append(summary)
        
        return matching_summaries
    
    
    def cleanup_old_summaries(self, location: str, days_old: int = 30) -> int:
        """Remove summaries older than specified days from a location document"""
        from datetime import datetime, timedelta
        
        document = self._load_document(location)
        summaries = document.get("summaries", [])
        
        cutoff_date = datetime.now() - timedelta(days=days_old)
        
        filtered_summaries = []
        removed_count = 0
        
        for summary in summaries:
            try:
                summary_date = datetime.fromisoformat(summary.get("timestamp", ""))
                if summary_date > cutoff_date:
                    filtered_summaries.append(summary)
                else:
                    removed_count += 1
            except:
                # Keep summaries with invalid dates
                filtered_summaries.append(summary)
        
        if removed_count > 0:
            document["summaries"] = filtered_summaries
            document["summary_count"] = len(filtered_summaries)
            document["last_updated"] = datetime.now().isoformat()
            self._save_document(location, document)
            print(f"🧹 Removed {removed_count} old summaries from {location}")
        
        return removed_count
    
    def get_location_context_text(self, location: str) -> str:
        """
        Get all summaries from a location as simple readable text for Agent-1 context
        
        Args:
            location: Location name (e.g., "Koramangala")
            
        Returns:
            String with all summaries formatted for LLM context
        """
        try:
            document = self._load_document(location)
            summaries = document.get("summaries", [])
            
            if not summaries:
                return f"No recent information available for {location}."
            
            # Format all summaries as readable text
            context_lines = [f"RECENT INFORMATION ABOUT {location.upper()}:"]
            context_lines.append("=" * 50)
            
            for i, summary in enumerate(summaries, 1):
                summary_text = summary.get("summary", "")
                timestamp = summary.get("timestamp", "")[:10]  # Date only
                category = summary.get("category", "general")
                
                if summary_text:
                    context_lines.append(f"{i}. [{timestamp}] {summary_text}")
            
            context_lines.append("=" * 50)
            context_lines.append(f"Total entries: {len(summaries)}")
            
            return "\n".join(context_lines)
            
        except Exception as e:
            return f"Error retrieving information for {location}: {str(e)}"
    
    def has_location_data(self, location: str) -> bool:
        """Check if a location has any summary data"""
        try:
            document = self._load_document(location)
            return document.get("summary_count", 0) > 0
        except:
            return False 