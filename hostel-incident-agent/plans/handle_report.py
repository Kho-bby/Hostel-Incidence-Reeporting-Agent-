"""
C1: Report Intake Capability
Handles new incident submissions (F1, F2)
"""

import json
from datetime import datetime
from spade.behaviour import CyclicBehaviour
from spade.message import Message

class HandleReportBehaviour(CyclicBehaviour):
    """
    Plan 1: Handle New Report
    Trigger: New submission event
    Goal: G1.1, G1.2, G1.3, G2.1
    """
    
    async def run(self):
        msg = await self.receive(timeout=10)
        
        if msg:
            logger.info(f"Received new report from {msg.sender}")
            
            try:
                report_data = json.loads(msg.body)
                
                # Validate required fields
                required_fields = ["reporter", "location", "description", "type"]
                missing_fields = [field for field in required_fields if field not in report_data]
                
                if missing_fields:
                    await self._handle_incomplete_report(msg.sender, missing_fields, report_data)
                    return
                
                # Generate incident ID
                incident_id = self.agent.kb.get_next_id()
                
                # Create incident record
                incident = {
                    "incident_id": incident_id,
                    "timestamp": datetime.now().isoformat(),
                    "reporter": {
                        "name": report_data.get("reporter"),
                        "student_id": report_data.get("student_id", "unknown"),
                        "jid": str(msg.sender),
                        "room": report_data.get("location")
                    },
                    "incident_details": {
                        "category": "unclassified",
                        "description": report_data.get("description"),
                        "location": report_data.get("location"),
                        "initial_priority": "PENDING"
                    },
                    "status": {
                        "current": "received",
                        "assigned_to": None,
                        "assigned_at": None,
                        "escalation_level": 0
                    },
                    "timeline": [
                        {"action": "reported", "timestamp": datetime.now().isoformat()}
                    ],
                    "communications": []
                }
                
                # Store incident
                self.agent.kb.add_incident(incident)
                self.agent.active_incidents[incident_id] = incident
                
                # Send acknowledgment
                await self._send_acknowledgment(msg.sender, incident_id)
                
                # Trigger analysis
                self.agent.current_incident = incident
                
                logger.info(f"Incident {incident_id} recorded successfully")
                
            except json.JSONDecodeError:
                logger.error(f"Invalid JSON from {msg.sender}")
                await self._send_error(msg.sender, "Invalid report format")
            except Exception as e:
                logger.error(f"Error handling report: {e}")
                await self._send_error(msg.sender, f"System error: {str(e)}")
    
    async def _handle_incomplete_report(self, sender_jid, missing_fields, partial_data):
        draft_id = f"DRAFT-{datetime.now().strftime(&#39;%Y%m%d%H%M%S&#39;)}"
        draft = {
            "draft_id": draft_id,
            "timestamp": datetime.now().isoformat(),
            "reporter_jid": str(sender_jid),
            "partial_data": partial_data,
            "missing_fields": missing_fields
        }
        
        self.agent.kb.set(f"draft_{draft_id}", draft)
        
        msg = Message(to=str(sender_jid))
        msg.set_metadata("performative", "failure")
        msg.set_metadata("type", "incomplete_report")
        msg.body = json.dumps({
            "error": "incomplete_report",
            "message": f"Your report is missing: {&#39;, &#39;.join(missing_fields)}",
            "draft_id": draft_id,
            "instruction": "Please resubmit with all required fields"
        })
        
        await self.send(msg)
    
    async def _send_acknowledgment(self, student_jid, incident_id):
        msg = Message(to=str(student_jid))
        msg.set_metadata("performative", "inform")
        msg.set_metadata("type", "acknowledgment")
        msg.body = json.dumps({
            "incident_id": incident_id,
            "status": "received",
            "message": f"Your incident report #{incident_id} has been received. You will receive updates as we process it.",
            "timestamp": datetime.now().isoformat()
        })
        
        await self.send(msg)
    
    async def _send_error(self, student_jid, error_msg):
        msg = Message(to=str(student_jid))
        msg.set_metadata("performative", "failure")
        msg.set_metadata("type", "error")
        msg.body = json.dumps({
            "error": "processing_error",
            "message": error_msg
        })
        
        await self.send(msg)

