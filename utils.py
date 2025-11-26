from typing import List, Dict, Any

def email_preview(email: Dict[str, Any]) -> str:
    return f"{email.get('sender')} — {email.get('subject')} ({email.get('timestamp')})"
