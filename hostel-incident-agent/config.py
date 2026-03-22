# XMPP Configuration
XMPP_SERVER = "localhost"
AGENT_JID = "incident-agent@localhost"
AGENT_PASSWORD = "agent123"

# Department Contacts (simulated emails/JIDs)
DEPARTMENTS = {
    "security": "security@localhost",
    "maintenance": "maintenance@localhost",
    "management": "management@localhost"
}

# Priority Rules
PRIORITY_KEYWORDS = {
    "HIGH": ["theft", "stolen", "fire", "flood", "emergency", "bleeding", "assault", "break-in"],
    "MEDIUM": ["power", "outage", "noise", "party", "water", "leak", "broken", "damage"],
    "LOW": ["suggestion", "inquiry", "feedback", "minor", "cleaning"]
}

# Escalation thresholds (hours)
ESCALATION_THRESHOLDS = {
    "HIGH": {"reminder": 1, "supervisor": 2, "management": 4},
    "MEDIUM": {"reminder": 4, "supervisor": 8, "management": 12},
    "LOW": {"reminder": 8, "supervisor": 24, "management": 48}
}

# Response time expectations (minutes)
RESPONSE_TIMES = {
    "HIGH": 30,
    "MEDIUM": 120,
    "LOW": 480
}

# Night hours (for noise complaint priority)
NIGHT_HOURS_START = 23  # 11 PM
NIGHT_HOURS_END = 6     # 6 AM

