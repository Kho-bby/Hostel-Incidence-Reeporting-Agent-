#!/usr/bin/env python3
"""
Hostel Incident Reporting Agent - Main Entry Point
DCIT 403 Semester Project
"""

import asyncio
import logging
from datetime import datetime
from agent import IncidentAgent
from config import AGENT_JID, AGENT_PASSWORD

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    """Main function to start the agent"""
    
    # Create and start the agent
    agent = IncidentAgent(AGENT_JID, AGENT_PASSWORD)
    
    try:
        await agent.start(auto_register=True)
        logger.info(f"Agent {AGENT_JID} started successfully at {datetime.now()}")
        
        # Keep the agent running
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("Shutting down agent...")
        await agent.stop()
    except Exception as e:
        logger.error(f"Error running agent: {e}")
        await agent.stop()

if __name__ == "__main__":
    asyncio.run(main())

