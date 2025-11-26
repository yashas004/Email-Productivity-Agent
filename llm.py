import os
import json
from typing import Dict, Any, List

GEMINI_KEY = os.getenv('GEMINI_API_KEY', 'AIzaSyCF0s8Djo4W1AHZUfn9wCvj23_raf0-Nks')

def _call_gemini(system: str, user: str, model: str = 'gemini-pro') -> str:
    try:
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_KEY)
        model_obj = genai.GenerativeModel(model)
        prompt = f"{system}\n\n{user}"
        response = model_obj.generate_content(prompt, generation_config=genai.types.GenerationConfig(max_output_tokens=512))
        return response.text.strip()
    except Exception as e:
        return f"__GEMINI_ERROR__ {e}"

def categorize_email(prompt_template: str, email_text: str, model: str='gemini-pro') -> str:
    system = "You are an email categorization assistant."
    user = prompt_template + "\n\nEmail:\n" + email_text
    if GEMINI_KEY:
        out = _call_gemini(system, user, model)
        if out.startswith("__GEMINI_ERROR__"):
            return _categorize_fallback(email_text)
        return out.split('\n')[0].strip()
    return _categorize_fallback(email_text)

def extract_actions(prompt_template: str, email_text: str, model: str='gemini-pro') -> List[Dict[str, Any]]:
    system = "You are an action item extractor. Output JSON array as instructed."
    user = prompt_template + "\n\nEmail:\n" + email_text
    if GEMINI_KEY:
        out = _call_gemini(system, user, model)
        if out.startswith("__GEMINI_ERROR__"):
            return _extract_fallback(email_text)
        try:
            return json.loads(out)
        except Exception:
            return _extract_fallback(email_text)
    return _extract_fallback(email_text)

def draft_reply(prompt_template: str, email_text: str, model: str='gemini-pro') -> Dict[str, Any]:
    system = "You are an email drafting assistant. Output JSON as instructed."
    user = prompt_template + "\n\nEmail:\n" + email_text
    if GEMINI_KEY:
        out = _call_gemini(system, user, model)
        if out.startswith("__GEMINI_ERROR__"):
            return _draft_fallback(email_text)
        try:
            return json.loads(out)
        except Exception:
            return _draft_fallback(email_text)
    return _draft_fallback(email_text)

def _categorize_fallback(email_text: str) -> str:
    t = email_text.lower()
    if any(x in t for x in ["unsubscribe", "newsletter", "digest"]):
        return "Newsletter"
    if any(x in t for x in ["congratulations", "prize", "click"]):
        return "Spam"
    if any(x in t for x in ["please", "can you", "could you", "action", "deadline", "by ", "confirm"]):
        return "To-Do"
    return "Important"

def _extract_fallback(email_text: str) -> List[Dict[str, str]]:
    tasks = []
    lower = email_text.lower()
    if "please" in lower or "can you" in lower or "could you" in lower or "confirm" in lower:
        tasks.append({"task": "Respond to request in email", "deadline": ""})
    return tasks

def _draft_fallback(email_text: str) -> Dict[str, Any]:
    subj = "Re: " + (email_text.split('\n',1)[0][:40])
    body = "Thanks for the message. I\'ll follow up shortly with details."
    return {"subject": subj, "body": body, "suggested_followups": []}
