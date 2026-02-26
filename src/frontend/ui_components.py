import streamlit as st
import time
import api_client


def render_state_badges(state: dict):
    """Renders professional status badges based on the state."""
    st.markdown("---")
    st.markdown("### 📊 Workflow Status Dashboard")

    cols = st.columns(3)

    # Run Status
    with cols[0]:
        status = state.get("status", "unknown")
        if status == "completed":
            st.success("✅ Run Status: Completed")
        elif status == "interrupted":
            st.warning("⏳ Run Status: Waiting for Approval")
        else:
            st.info(f"🔄 Run Status: {status.title()}")

    # Approvals
    with cols[1]:
        is_approved = state.get("is_approved")
        if is_approved is True:
            st.success("👍 Approval: Granted")
        elif is_approved is False:
            st.error("👎 Approval: Pending / Rejected")
        else:
            st.info("⚪ Approval: Not Checked Yet")

    # Draft Status
    with cols[2]:
        if state.get("draft"):
            st.success("📝 Draft: Generated")
        else:
            st.info("⚪ Draft: Pending")


def render_json_viewer(state: dict):
    """Renders the raw JSON state professionally."""
    with st.expander("🛠️ View Raw API State (JSON)", expanded=False):
        st.json(state)


def poll_until_status_changes(
    thread_id: str, current_status: str, max_retries: int = 15
):
    """Polls the API until the status is no longer the current_status."""
    with st.spinner("🤖 AI Agents are working..."):
        for _ in range(max_retries):
            time.sleep(2)
            state = api_client.get_workflow_state(thread_id)
            if state and state.get("status") != current_status:
                return state
    return None
