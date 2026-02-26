import asyncio
import uuid

from src.graph.workflow import define_parallel_workflow

app_graph = define_parallel_workflow()


async def start_workflow(topic: str, thread_id: str):
    inputs = {"topic": topic, "is_approved": False}
    config = {"configurable": {"thread_id": thread_id}}

    # Run in background thread so we don't block the main event loop
    def run_graph():
        try:
            for _ in app_graph.stream(inputs, config=config):
                pass
        except Exception as e:
            print(f"Error in graph execution: {e}")

    await asyncio.to_thread(run_graph)


def get_workflow_state(thread_id: str) -> dict:
    config = {"configurable": {"thread_id": thread_id}}
    state_snap = app_graph.get_state(config)

    if not state_snap or not state_snap.values:
        return None

    # Get copy of values
    values = dict(state_snap.values)

    status = "running"
    if not state_snap.next:
        status = "completed"
    elif "graphics_step" in state_snap.next or "seo_step" in state_snap.next:
        # Based on graph setup, the interrupt is before graphics_step
        status = "interrupted"

    values["status"] = status
    return values


async def resume_workflow(thread_id: str, is_approved: bool):
    config = {"configurable": {"thread_id": thread_id}}

    # We update the state with the user's decision
    app_graph.update_state(config, {"is_approved": is_approved})

    # and then resume graph run by passing None to stream
    def run_resume():
        try:
            for _ in app_graph.stream(None, config=config):
                pass
        except Exception as e:
            print(f"Error in resume graph execution: {e}")

    await asyncio.to_thread(run_resume)
