import streamlit as st
import json
from pathlib import Path
from db import (
    load_mock_inbox,
    get_emails,
    save_processed,
    save_prompt,
    load_prompts,
    initialize_db,
    get_email,
    save_draft,
    export_drafts,
)
from llm import categorize_email, extract_actions, draft_reply

ROOT = Path(__file__).parent
DB = "email_agent.db"

st.set_page_config(page_title="Email Productivity Agent", layout="wide")
st.title("Email Productivity Agent")

initialize_db(DB)

with st.sidebar:
    st.header("Ingestion")
    if st.button("Load Mock Inbox"):
        load_mock_inbox(str(ROOT / "mock_inbox.json"), DB)
        st.success("Mock inbox loaded into DB")

    st.header("Prompt Brain")
    prompts_path = ROOT / "prompts.json"
    prompts = {}
    if prompts_path.exists():
        try:
            prompts = json.loads(prompts_path.read_text(encoding='utf-8'))
        except Exception:
            prompts = {}

    db_prompts = load_prompts(DB)
    # seed DB with defaults if missing
    for k, v in prompts.items():
        if k not in db_prompts:
            save_prompt(k, v, DB)

    db_prompts = load_prompts(DB)
    cat_prompt = st.text_area("Categorization Prompt", value=db_prompts.get('categorization', prompts.get('categorization', '')), height=140)
    act_prompt = st.text_area("Action Extraction Prompt", value=db_prompts.get('action_extraction', prompts.get('action_extraction', '')), height=140)
    reply_prompt = st.text_area("Auto-Reply Prompt", value=db_prompts.get('auto_reply', prompts.get('auto_reply', '')), height=140)

    if st.button("Save Prompts"):
        # persist to DB and prompts.json
        save_prompt('categorization', cat_prompt, DB)
        save_prompt('action_extraction', act_prompt, DB)
        save_prompt('auto_reply', reply_prompt, DB)
        try:
            prompts_out = {
                'categorization': cat_prompt,
                'action_extraction': act_prompt,
                'auto_reply': reply_prompt
            }
            prompts_path.write_text(json.dumps(prompts_out, indent=2), encoding='utf-8')
        except Exception:
            pass
        st.success("Prompts saved to DB and prompts.json")

    st.header("Processing")
    if st.button("Ingest & Process All"):
        emails = get_emails(DB)
        for e in emails:
            text = f"Subject: {e['subject']}\nFrom: {e['sender']}\n\n{e['body']}"
            cat = categorize_email(cat_prompt, text)
            actions = extract_actions(act_prompt, text)
            draft = draft_reply(reply_prompt, text)
            save_processed(e['id'], cat, actions, draft)
        st.success("Processed all emails")

    st.markdown("---")
    st.write("Database: ", DB)
    if st.button("Export Drafts to JSON"):
        path = export_drafts()
        st.success(f"Drafts exported to {path}")

st.header("Inbox")
emails = get_emails(DB)
for e in emails:
    cols = st.columns([3, 8, 2, 2])
    cols[0].text(e['sender'])
    cols[1].markdown(f"**{e['subject']}**\n\n{e['body'][:200]}...")
    cols[2].write(e['category'] or "—")
    if cols[3].button("Open", key=f"open_{e['id']}"):
        st.session_state['selected'] = e['id']

sel = st.session_state.get('selected')
if sel:
    details = get_email(sel, DB)
    st.subheader(f"Email: {details.get('subject')}")
    st.write(f"From: {details.get('sender')} — {details.get('timestamp')}")
    st.write(details.get('body'))
    st.write("**Category:**", details.get('category'))
    st.write("**Extracted Actions:**")
    st.json(details.get('actions', []))

    st.write("---")
    st.subheader("Processing / Drafts")
    proc_col1, proc_col2 = st.columns([1, 1])
    if proc_col1.button("Process This Email"):
        text = f"Subject: {details['subject']}\nFrom: {details['sender']}\n\n{details['body']}"
        cat = categorize_email(cat_prompt, text)
        actions = extract_actions(act_prompt, text)
        draft = draft_reply(reply_prompt, text)
        save_processed(details['id'], cat, actions, draft)
        st.experimental_rerun()

    # Show existing draft and allow editing
    draft_obj = details.get('draft') or {'subject': f"Re: {details.get('subject')}", 'body': '', 'suggested_followups': []}
    st.write("**Generated Draft (editable)**")
    dsub = st.text_input("Draft Subject", value=draft_obj.get('subject', ''), key=f"draft_sub_{sel}")
    dbody = st.text_area("Draft Body", value=draft_obj.get('body', ''), height=240, key=f"draft_body_{sel}")
    if st.button("Save Draft Changes"):
        new_draft = {'subject': dsub, 'body': dbody, 'suggested_followups': draft_obj.get('suggested_followups', [])}
        save_draft(details['id'], new_draft, DB)
        st.success("Draft saved")
        st.experimental_rerun()

    st.write("---")
    st.subheader("Email Agent Chat")
    query = st.text_input("Ask the agent (e.g., 'Summarize this email')", key=f"query_{sel}")
    tone = st.selectbox("Tone for reply", ["Polite", "Casual", "Formal"], key=f"tone_{sel}")
    if st.button("Ask Agent") and query:
        email_text = f"Subject: {details['subject']}\nFrom: {details['sender']}\n\n{details['body']}"
        merged_prompt = reply_prompt + "\nUser instruction: " + query + f"\nTone: {tone}"
        resp = draft_reply(merged_prompt, email_text)
        st.write("Agent Response:")
        st.json(resp)
        if st.button("Save Agent Draft"):
            save_draft(details['id'], resp, DB)
            st.success("Agent draft saved")
