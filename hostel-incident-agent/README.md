# Hostel Incident Reporting Agent System

## Overview
An intelligent agent for managing hostel incident reports, built with SPADE (Smart Python Agent Development Environment). The agent receives, categorizes, prioritizes, routes, and tracks incidents.

## Requirements
- Python 3.9+
- SPADE library
- XMPP server (Prosody recommended)

## Installation

1. **Navigate to project:**
```bash
cd hostel-incident-agent
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
```

3. **Install dependencies:**
```bash
pip install -r ../requirements.txt
```

4. **Set up XMPP server (Prosody):**
```bash
sudo apt install prosody  # On Ubuntu/Debian
sudo systemctl start prosody

# Create agent account
sudo prosodyctl adduser incident-agent@localhost
# Set password: agent123
```

5. **Configure agent credentials:**
Edit `config.py` with your XMPP credentials.

## Running the Agent

```bash
python main.py
```

## Running Simulation

```bash
python simulation/incident_generator.py
```

## Testing

The agent will:
- Receive incident reports
- Categorize (theft, power, water, noise)
- Assign priority (HIGH/MEDIUM/LOW)
- Route to appropriate department
- Track progress and escalate if needed
- Send notifications

