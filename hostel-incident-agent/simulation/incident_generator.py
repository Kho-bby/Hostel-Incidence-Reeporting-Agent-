#!/usr/bin/env python3
"""
Incident Generator for Simulation
Generates test incidents to demonstrate agent functionality
"""

import asyncio
import json
import random
from datetime import datetime
from spade.message import Message
from agent import IncidentAgent
import logging

logger = logging.getLogger(__name__)

# Sample incidents for testing all scenarios
SAMPLE_INCIDENTS = [
    # Scenario 1: Theft Report (HIGH priority)
    {
        "reporter": "Alex Mensah",
        "student_id": "STU-1234",
        "location": "Block-C-204",
        "description": "Laptop stolen between 10pm-2am",
        "type": "theft"
    },
    # Scenario 2: Power Outage (MEDIUM priority)
    {
        "reporter": "Sarah Johnson",
        "student_id": "STU-5678",
        "location": "Block-C Common Room",
        "description": "Power outage affecting all rooms in Block C",
        "type": "power"
    },
    # Scenario 3: Water Leakage (LOW priority)
    {
        "reporter": "Maria Garcia",
        "student_id": "STU-9012",
        "location": "Block-C-204 Bathroom",
        "description": "Small water leak from bathroom pipe",
        "type": "water"
    },
    # Scenario 4: Noise Complaint (HIGH priority - night time)
    {
        "reporter": "John Doe",
        "student_id": "STU-3456",
        "location": "Block-C-310",
        "description": "Loud music after midnight disturbing sleep",
        "type": "noise"
    }
]

async def main():
    # Agent JID to send to
    agent_jid = "incident-agent@localhost"
    
    print("=== Hostel Incident Reporting Simulation ===")
    print("Sending test incidents to agent...")
    
    for i, incident in enumerate(SAMPLE_INCIDENTS, 1):
        print(f"\n--- Test Incident {i}: {incident[&#39;reporter&#39;]} ---")
        
        msg = Message(to=agent_jid)
        msg.set_metadata("performative", "inform")
        msg.set_metadata("type", "incident_report")
        msg.body = json.dumps(incident)
        
        print(f"Sending report: {incident[&#39;description&#39;]}")
        print(f"Expected: Category={incident[&#39;type&#39;].upper()}, Priority based on keywords/time")
        
        # Simulate sending (in real system this would connect to XMPP)
        print(f"[SIMULATED] Message sent to {agent_jid}")
        
        # Wait 2 seconds between incidents
        await asyncio.sleep(2)
    
    print("\n=== Simulation Complete ==")
    print("In a real deployment, you would see:")
    print("1. Immediate acknowledgment")
    print("2. Category/priority assignment")
    print("3. Routing to department")
    print("4. Progress monitoring/escalation")
    print("5. Student notifications")

if __name__ == "__main__":
    asyncio.run(main())

