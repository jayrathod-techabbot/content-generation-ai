import streamlit as st
import time
import api_client
from ui_components import (
    render_state_badges,
    render_json_viewer,
    poll_until_status_changes,
)

# 1. Setup
st.set_page_config(page_title="AI Strategist Portal", layout="wide", page_icon="🚀")
st.title("💼 AI Content Strategist Pro")
st.markdown(
    "Welcome to the fully autonomous AI Marketing Engine. Enter a topic below to orchestrate parallel agent workflows."
)

# Setup Session State for Thread Management
if "thread_id" not in st.session_state:
    st.session_state.thread_id = None
if "current_state" not in st.session_state:
    st.session_state.current_state = None

# --- SIDEBAR ---
with st.sidebar:
    st.header("🎯 Content Configuration")
    topic_input = st.text_input("Target Topic / Keyword", "The Future of AI in 2026")

    if st.button(
        "🚀 Execute Content Strategy", use_container_width=True, type="primary"
    ):
        # Reset current run
        st.session_state.thread_id = None
        st.session_state.current_state = None

        # Start new workflow
        st.session_state.thread_id = api_client.start_workflow(topic_input)

        if st.session_state.thread_id:
            st.success(f"Started Workflow: {st.session_state.thread_id[:8]}...")
            new_state = poll_until_status_changes(st.session_state.thread_id, "running")
            # We want to unconditionally fetch the state here because it might take >30s and stay 'running', but we should show it anyway.
            state_fetch = api_client.get_workflow_state(st.session_state.thread_id)
            if state_fetch:
                st.session_state.current_state = state_fetch
                st.rerun()
        else:
            st.error("Failed to start workflow API.")

    if st.session_state.thread_id:
        st.divider()
        st.caption(f"Active Thread: `{st.session_state.thread_id}`")
        if st.button("♻️ Reset Workspace", use_container_width=True):
            st.session_state.thread_id = None
            st.session_state.current_state = None
            st.rerun()

# --- MAIN SCREEN LOGIC ---
if st.session_state.thread_id and st.session_state.current_state:
    state = st.session_state.current_state

    # 1. Dashboard Status
    render_state_badges(state)

    # 2. Strategy & Draft Review Phase
    st.markdown("---")
    st.subheader("📝 Review & Edit Content")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.info("🧠 **AI Strategic Direction**")
        st.write(state.get("strategy") or "No strategy generated.")

    with col2:
        st.success("✍️ **Editable Content Draft**")
        edited_draft = st.text_area(
            "Modify the draft below before final approval:",
            value=state.get("draft") or "",
            height=400,
            key="draft_editor",
        )

    # 3. Decision / Action Area
    if state.get("status") == "interrupted":
        st.markdown("---")
        st.subheader("⚠️ Human-in-the-Loop Approval Required")
        st.markdown(
            "The system has paused before generating Graphics and SEO. Please review the draft."
        )

        st.warning(
            "If you altered the draft manually in the UI above, note that this simplistic API implementation approves *as is*. Real apps might send the Edited draft back."
        )

        action_col1, action_col2 = st.columns(2)
        with action_col1:
            if st.button(
                "✅ Approve & Run Final Agents (Graphics/SEO)",
                type="primary",
                use_container_width=True,
            ):
                api_client.resume_workflow(st.session_state.thread_id, is_approved=True)

                # Poll logic to wait for the graph to finish
                poll_until_status_changes(st.session_state.thread_id, "interrupted")
                # Unconditionally get state
                state_fetch = api_client.get_workflow_state(st.session_state.thread_id)
                if state_fetch:
                    st.session_state.current_state = state_fetch
                st.rerun()
        with action_col2:
            st.button(
                "❌ Reject (Currently not fully handled by graph)",
                type="secondary",
                use_container_width=True,
            )

    # 4. Final Output Phase
    elif state.get("status") == "completed":
        st.markdown("---")
        st.subheader("🎉 Final Output Assets")

        res1, res2 = st.columns(2)
        with res1:
            st.markdown("### 🎨 Graphics Specs")
            st.info(state.get("graphics") or "No graphics found.")
        with res2:
            st.markdown("### 🔍 SEO Metadata")
            st.success(state.get("seo") or "No SEO found.")

        st.markdown("### 📥 Export")

        # Download API Endpoint directly as URL
        export_url = (
            f"http://127.0.0.1:8000/api/v1/content/{st.session_state.thread_id}/export"
        )
        st.markdown(
            f"[Download PDF Report]({export_url})",
            help="Click to download the PDF generated by the backend API.",
        )

    # Show raw state at bottom
    render_json_viewer(state)

elif st.session_state.thread_id:
    # We have a thread ID but are loading state
    st.info("Still generating... (Try refreshing state manually)")
    if st.button("🔄 Refresh State from Server"):
        state_fetch = api_client.get_workflow_state(st.session_state.thread_id)
        if state_fetch:
            st.session_state.current_state = state_fetch
        st.rerun()
else:
    # No active thread
    st.info("👈 Enter a topic and click **Execute Content Strategy** to begin.")
