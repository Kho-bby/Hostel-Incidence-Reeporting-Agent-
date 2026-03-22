"""
C2: Incident Analysis Capability
Categorizes and prioritizes incidents (F3, F4)
"""

import json
from datetime import datetime
from spade.behaviour import OneShotBehaviour
from spade.message import Message

class AnalyzeIncidentBehaviour(OneShotBehaviour):
    """
    Plan 2: Analyze Incident
    Trigger: Report validated
    Goal: G1.2, G1.3
    """
    
    def __init__(self):
        super().__init__()
        self.incident = None
    
    async def run(self):
        self.incident = getattr(self.agent, 'current_incident', None)
        
        if not self.incident:
            logger.warning("No incident to analyze")
            return
        
        incident_id = self.incident["incident_id"]
        logger.info(f"Analyzing incident {incident_id}")
        
        description = self.incident["incident_details"]["description"].lower()
        category = self.incident["incident_details"].get("type", "").lower()
        location = self.incident["incident_details"]["location"]
        timestamp = datetime.fromisoformat(self.incident["timestamp"])
        
        # Categorize incident
        category = self._categorize_incident(description, category)
        self.incident["incident_details"]["category"] = category
        
        # Assess priority
        priority = self._assess_priority(description, category, timestamp)
        self.incident["incident_details"]["initial_priority"] = priority
        self.incident["status"]["priority"] = priority
        
        # Update timeline
        self.incident["timeline"].append({
            "action": "analysis_complete",
            "timestamp": datetime.now().isoformat(),
            "result": {
                "category": category,
                "priority": priority
            }
        })
        
        # Store updated incident
        self.agent.kb.update_incident(incident_id, self.incident)
        self.agent.active_incidents[incident_id] = self.incident
        
        logger.info(f"Analysis complete: {incident_id} -> Category: {category}, Priority: {priority}")
        
        # Trigger routing
        self.agent.current_incident = self.incident
        routing_behaviour = RouteIncidentBehaviour()
        self.agent.add_behaviour(routing_behaviour)
    
    def _categorize_incident(self, description: str, reported_category: str) -> str:
        category_keywords = {
            "theft": ["stolen", "thief", "robbery", "missing", "laptop", "phone", "wallet"],
            "power": ["power", "electricity", "light", "outage", "blackout", "fuse"],
            "water": ["water", "leak", "pipe", "flood", "wet", "bathroom", "toilet"],
            "noise": ["noise", "loud", "music", "party", "shouting", "disturbance"],
            "infrastructure": ["broken", "damage", "crack", "door", "window", "furniture"],
            "safety": ["fight", "argument", "harassment", "suspicious", "stranger"],
            "cleaning": ["clean", "dirty", "trash", "garbage", "rubbish", "sweep"]
        }
        
        for cat, keywords in category_keywords.items():
            if reported_category in cat or cat in reported_category:
                return cat
        
        for category, keywords in category_keywords.items():
            for keyword in keywords:
                if keyword in description:
                    return category
        
        return "other"
    
    def _assess_priority(self, description: str, category: str, timestamp: datetime) -> str:
        priority_keywords = self.agent.kb.get("priority_keywords", {})
        
        for keyword in priority_keywords.get("HIGH", []):
            if keyword in description:
                return "HIGH"
        
        night_hours = self.agent.kb.get("night_hours", {"start": 23, "end": 6})
        current_hour = timestamp.hour
        
        if category == "noise" and (current_hour >= night_hours["start"] or current_hour < night_hours["end"]):
            return "HIGH"
        
        for keyword in priority_keywords.get("MEDIUM", []):
            if keyword in description:
                return "MEDIUM"
        
        return "LOW"

