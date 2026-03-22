"""
C3: Routing Capability
Routes incidents to appropriate department (F5)
"""

import json
from datetime import datetime
from spade.behaviour import OneShotBehaviour
from spade.message import Message

class RouteIncidentBehaviour(OneShotBehaviour):
    """
    Plan 3: Route Incident
    Trigger: Analysis complete
    Goal: G1.4
    """
    
    def __init__(self):
        super().__init__()
        self.incident = None
    
    async def run(self):
        self.incident = getattr(self.agent, 'current_incident', None)
        
        if not self.incident:
            logger.warning("No incident to route")
            return
        
        incident_id = self.incident["incident_id"]
        category = self.incident["incident_details"]["category"]
        priority = self.incident["incident_details"]["initial_priority"]
        
        logger.info(f"Routing incident {incident_id} (Category: {category}, Priority: {priority})")
        
        department = self._determine_department(category, priority)
        
        staff = self.agent.kb.get("staff", {})
        department_info = staff.get(department, {})
        department_jid = department_info.get("jid")
        
        if not department_jid:
            logger.error(f"No JID found for department: {department}")
            await self._handle_routing_failure("no_department_contact")
            return
        
        await self._notify_department(department, department_jid)
        
        self.incident["status"]["current"] = "assigned"
        self.incident["status"]["assigned_to"] = department
        self.incident["status"]["assigned_at"] = datetime.now().isoformat()
        
        self.incident["timeline"].append({
            "action": f"assigned_to_{department}",
            "timestamp": datetime.now().isoformat()
        })
        
        self.agent.kb.update_incident(incident_id, self.incident)
        self.agent.active_incidents[incident_id] = self.incident
        
        logger.info(f"Incident {incident_id} routed to {department}")
    
    def _determine_department(self, category: str, priority: str) -> str:
        department_map = {
            "theft": "security",
            "safety": "security",
            "noise": "security" if priority == "HIGH" else "maintenance",
            "power": "maintenance",
            "water": "maintenance",
            "infrastructure": "maintenance",
            "cleaning": "maintenance",
            "other": "management"
        }
        
        return department_map.get(category, "management")
    
    async def _notify_department(self, department: str, department_jid: str):
        incident_id = self.incident["incident_id"]
        priority = self.incident["incident_details"]["initial_priority"]
        
        msg = Message(to=department_jid)
        msg.set_metadata("performative", "inform")
        msg.set_metadata("type", "new_incident")
        msg.body = json.dumps({
            "incident_id": incident_id,
            "priority": priority,
            "category": self.incident["incident_details"]["category"],
            "location": self.incident["incident_details"]["location"],
            "description": self.incident["incident_details"]["description"],
            "reported_at": self.incident["timestamp"],
            "required_action": f"Please acknowledge and address this {priority} priority incident",
            "response_timeout": self.agent.kb.get("staff", {}).get(department, {}).get("response_time", 30)
        })
        
        await self.send(msg)
        
        logger.info(f"Notification sent to {department} for incident {incident_id}")
    
    async def _handle_routing_failure(self, reason: str):
        incident_id = self.incident["incident_id"]
        
        self.incident["status"]["current"] = "routing_failed"
        self.incident["timeline"].append({
            "action": "routing_failed",
            "timestamp": datetime.now().isoformat(),
            "reason": reason
        })
        
        self.agent.kb.update_incident(incident_id, self.incident)
        
        admin_msg = Message(to="admin@localhost")
        admin_msg.set_metadata("performative", "failure")
        admin_msg.set_metadata("type", "system_alert")
        admin_msg.body = json.dumps({
            "alert": "routing_failure",
            "incident_id": incident_id,
            "reason": reason,
            "action_required": "Manual intervention needed"
        })
        
        await self.send(admin_msg)

