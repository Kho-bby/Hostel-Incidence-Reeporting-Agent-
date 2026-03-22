"""
Knowledge Base - Agent's Beliefs
Stores all persistent knowledge for the agent
"""

import json
import os
from typing import Any, Dict, Optional
from datetime import datetime

class KnowledgeBase:
    """
    Simple key-value store for agent beliefs
    In a production system, this would connect to a database
    """
    
    def __init__(self, storage_file: str = "data/storage.json"):
        self.storage_file = storage_file
        self.beliefs: Dict[str, Any] = {}
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(storage_file), exist_ok=True)
        
        # Load existing data if available
        self._load()
    
    def _load(self):
        """Load beliefs from persistent storage"""
        try:
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r') as f:
                    self.beliefs = json.load(f)
        except Exception as e:
            print(f"Error loading knowledge base: {e}")
            self.beliefs = {}
    
    def _save(self):
        """Save beliefs to persistent storage"""
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(self.beliefs, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving knowledge base: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve a belief by key"""
        return self.beliefs.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set a belief value"""
        self.beliefs[key] = value
        self._save()
    
    def update(self, key: str, value: Any):
        """Update a nested belief structure"""
        if key in self.beliefs and isinstance(self.beliefs[key], dict):
            self.beliefs[key].update(value)
        else:
            self.beliefs[key] = value
        self._save()
    
    def delete(self, key: str):
        """Remove a belief"""
        if key in self.beliefs:
            del self.beliefs[key]
            self._save()
    
    def get_next_id(self) -> str:
        """Generate next incident ID"""
        counter = self.get("incident_counter", 0) + 1
        self.set("incident_counter", counter)
        
        year = datetime.now().year
        return f"INC-{year}-{counter:04d}"
    
    def add_incident(self, incident: Dict) -> str:
        """Add a new incident to beliefs"""
        incident_id = incident.get("incident_id", self.get_next_id())
        incident["incident_id"] = incident_id
        
        # Store in beliefs with prefix
        self.set(f"incident_{incident_id}", incident)
        
        # Update index
        incidents = self.get("all_incidents", [])
        incidents.append(incident_id)
        self.set("all_incidents", incidents)
        
        return incident_id
    
    def get_incident(self, incident_id: str) -> Optional[Dict]:
        """Retrieve an incident by ID"""
        return self.get(f"incident_{incident_id}")
    
    def update_incident(self, incident_id: str, updates: Dict):
        """Update an existing incident"""
        incident = self.get_incident(incident_id)
        if incident:
            incident.update(updates)
            self.set(f"incident_{incident_id}", incident)
            return True
        return False
    
    def get_all_active_incidents(self) -> Dict[str, Dict]:
        """Get all incidents that are not resolved"""
        active = {}
        for inc_id in self.get("all_incidents", []):
            inc = self.get_incident(inc_id)
            if inc and inc.get("status", {}).get("current") not in ["resolved", "closed"]:
                active[inc_id] = inc
        return active

