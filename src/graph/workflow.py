from langgraph.graph import StateGraph, END
from src.graph.state import CalendarState
from src.graph.agents import *
from src.graph.memory import memory


def dispatch_node(state: CalendarState):
    """Fan-out hub: pass-through node that routes to parallel branches."""
    return state


def define_parallel_workflow():
    workflow = StateGraph(CalendarState)

    # 1. Add Nodes
    workflow.add_node("strategy_step", strategy_node)
    workflow.add_node("drafting_step", drafting_node)
    workflow.add_node("quality_check", quality_gate_node)
    workflow.add_node("dispatch", dispatch_node)
    workflow.add_node("graphics_step", graphics_node)
    workflow.add_node("seo_step", seo_node)

    # 2. Define Sequential Start
    workflow.set_entry_point("strategy_step")
    workflow.add_edge("strategy_step", "drafting_step")
    workflow.add_edge("drafting_step", "quality_check")

    def route_after_review(state: CalendarState):
        if state["is_approved"]:
            return "continue"
        return "fix"

    # 3. Route quality_check result — each key maps to a single node (string)
    workflow.add_conditional_edges(
        "quality_check",
        route_after_review,
        {
            "continue": "dispatch",  # go to fan-out hub
            "fix": "drafting_step",
        },
    )

    # 4. The Parallel Fork (Fan-Out) — dispatch fans out to both branches
    workflow.add_edge("dispatch", "graphics_step")
    workflow.add_edge("dispatch", "seo_step")

    # 5. Join (Fan-In) — both parallel branches end at END
    workflow.add_edge("graphics_step", END)
    workflow.add_edge("seo_step", END)

    return workflow.compile(checkpointer=memory, interrupt_before=["graphics_step"])
