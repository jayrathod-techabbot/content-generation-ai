from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import Response
import uuid

from src.api.schemas.content import (
    WorkflowStartRequest,
    WorkflowResponse,
    StateResponse,
    ApprovalRequest,
)
from src.services import graph_service
from src.services import pdf_service

router = APIRouter()


@router.post("/start", response_model=WorkflowResponse)
async def start_content_workflow(
    request: WorkflowStartRequest, background_tasks: BackgroundTasks
):
    """
    Initiates a new content generation graph with the provided topic.
    Returns the thread_id to track the status.
    """
    thread_id = str(uuid.uuid4())
    background_tasks.add_task(graph_service.start_workflow, request.topic, thread_id)
    return WorkflowResponse(thread_id=thread_id, status="started")


@router.get("/{thread_id}", response_model=StateResponse)
async def get_workflow_status(thread_id: str):
    """
    Retrieves the current state of the workflow by thread_id.
    Status can be 'running', 'interrupted', or 'completed'.
    """
    state = graph_service.get_workflow_state(thread_id)
    if not state:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return StateResponse(**state)


@router.post("/{thread_id}/resume", response_model=WorkflowResponse)
async def resume_workflow(
    thread_id: str, request: ApprovalRequest, background_tasks: BackgroundTasks
):
    """
    Resumes a workflow that has been interrupted for approval.
    """
    state = graph_service.get_workflow_state(thread_id)
    if not state:
        raise HTTPException(status_code=404, detail="Workflow not found")

    if state.get("status") != "interrupted":
        raise HTTPException(
            status_code=400,
            detail="Workflow is not currently interrupted waiting for approval",
        )

    background_tasks.add_task(
        graph_service.resume_workflow, thread_id, request.is_approved
    )
    return WorkflowResponse(thread_id=thread_id, status="resumed")


@router.get("/{thread_id}/export")
async def export_pdf(thread_id: str):
    """
    Exports the generated 'draft' markdown of the workflow to a valid PDF.
    """
    state = graph_service.get_workflow_state(thread_id)
    if not state:
        raise HTTPException(status_code=404, detail="Workflow not found")

    draft = state.get("draft")
    if not draft:
        raise HTTPException(status_code=400, detail="Draft has not been generated yet")

    try:
        pdf_bytes = pdf_service.markdown_to_pdf(draft)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    headers = {"Content-Disposition": f'attachment; filename="draft_{thread_id}.pdf"'}
    return Response(content=pdf_bytes, media_type="application/pdf", headers=headers)
