"""
Incident Agent - Core Agent Class
Implements the Incident Management Agent from Prometheus design
"""

import spade
import asyncio
import json
from datetime import datetime
from typing import Dict, List, Any
from spade.behaviour import CyclicBehaviour, PeriodicBehaviour
from spade.message import Message
from spade.template import Template

from plans.handle_report import HandleReportBehaviour
from plans.analyze_incident import AnalyzeIncidentBehaviour
from plans.route_incident import RouteIncidentBehaviour
from plans.monitor_progress import MonitorProgressBehaviour
from plans.escalate import EscalateBehaviour
from plans.notify import NotifyBehaviour
from beliefs.knowledge_base import KnowledgeBase
import config
import logging

logger = logging.getLogger(__name__)

class IncidentAgent(spade.agent.Agent):
    """
    Incident Management Agent
    
    Goals:
    - G1: Ensure timely incident resolution
    - G2: Maintain stakeholder satisfaction
    
    Percepts:
    - New incident reports
    - Staff updates
    - Time ticks
    - System events
    
    Actions:
    - Send notifications
    - Create/update tickets
    - Escalate incidents
    - Route to departments
    """
    
    def __init__(self, jid: str, password: str):
        super().__init__(jid, password)
        
        # Initialize knowledge base (beliefs)
        self.kb = KnowledgeBase()
        
        # Load initial data
        self._load_initial_data()
        
        # Track active incidents
        self.active_incidents: Dict[str, Dict] = {}
        
        logger.info(f"Agent {jid} initialized")
    
    def _load_initial_data(self):
        """Load initial knowledge into beliefs"""
        
        # Staff directory
        self.kb.set("staff", {
            "security": {
                "jid": config.DEPARTMENTS["security"],
                "response_time": config.RESPONSE_TIMES["HIGH"],
                "on_duty": True
            },
            "maintenance": {
                "jid": config.DEPARTMENTS["maintenance"],
                "response_time": config.RESPONSE_TIMES["MEDIUM"],
                "on_duty": True
            },
            "management": {
                "jid": config.DEPARTMENTS["management"],
                "response_time": config.RESPONSE_TIMES["LOW"],
                "on_duty": True
            }
        })
        
        # Escalation rules
        self.kb.set("escalation_rules", config.ESCALATION_THRESHOLDS)
        
        # Priority keywords
        self.kb.set("priority_keywords", config.PRIORITY_KEYWORDS)
        
        # Night hours
        self.kb.set("night_hours", {
            "start": config.NIGHT_HOURS_START,
            "end": config.NIGHT_HOURS_END
        })
        
        # Initialize incident counter
        self.kb.set("incident_counter", 0)
    
    async def setup(self):
        """Setup agent behaviours"""
        logger.info(f"Agent {self.jid} setting up...")
        
        # Report template for new incidents
        report_template = Template()
        report_template.set_metadata("performative", "inform")
        report_template.set_metadata("type", "incident_report")
        
        self.add_behaviour(HandleReportBehaviour(), report_template)
        
        # Staff update template
        staff_template = Template()
        staff_template.set_metadata("performative", "inform")
        staff_template.set_metadata("type", "staff_update")
        
        self.add_behaviour(StaffUpdateBehaviour(), staff_template)
        
        # Periodic monitoring (1 hour)
        self.add_behaviour(MonitorProgressBehaviour(period=3600))
        
        # Pattern detection (5 minutes)
        self.add_behaviour(PatternDetectionBehaviour(period=300))
        
        logger.info("Agent setup complete")

class StaffUpdateBehaviour(CyclicBehaviour):
    async def run(self):
        msg = await self.receive(timeout=10)
        if msg:
            try:
                data = json.loads(msg.body)
                incident_id = data.get("incident_id")
                status = data.get("status")
                department = data.get("department")
                
                if incident_id in self.agent.active_incidents:
                    self.agent.active_incidents[incident_id]["status"]["current"] = status
                    self.agent.active_incidents[incident_id]["timeline"].append({
                        "action": f"status_update_{status}",
                        "timestamp": datetime.now().isoformat(),
                        "source": department
                    })
                    
                    # Notify student
                    student_jid = self.agent.active_incidents[incident_id].get("reporter", {}).get("jid")
                    if student_jid:
                        notify_msg = Message(to=student_jid)
                        notify_msg.set_metadata("performative", "inform")
                        notify_msg.set_metadata("type", "status_update")
                        notify_msg.body = json.dumps({
                            "incident_id": incident_id,
                            "status": status,
                            "message": f"Your incident has been updated to: {status}"
                        })
                        await self.send(notify_msg)
                
                self.agent.kb.set(f"incident_{incident_id}", self.agent.active_incidents[incident_id])
                
            except Exception as e:
                logger.error(f"Error processing staff update: {e}")

class PatternDetectionBehaviour(PeriodicBehaviour):
    async def run(self):
        recent_incidents = {}
        
        for inc_id, inc in self.agent.active_incidents.items():
            inc_time = datetime.fromisoformat(inc["timestamp"])
            time_diff = (datetime.now() - inc_time).total_seconds() / 3600
            
            if time_diff <= 1:
                key = f"{inc[&#39;incident_details&#39;][&#39;location&#39;]}_{inc[&#39;incident_details&#39;][&#39;category&#39;]}"
                
                if key not in recent_incidents:
                    recent_incidents[key] = []
                recent_incidents[key].append(inc_id)
        
        for key, inc_list in recent_incidents.items():
            if len(inc_list) >= 3:
                logger.info(f"Pattern detected: {len(inc_list)} similar incidents at {key}")
                
                escalate_behaviour = self.agent.behaviours.get(&#39;EscalateBehaviour&#39;)
                if escalate_behaviour:
                    await escalate_behaviour.consolidate_incidents(inc_list)

