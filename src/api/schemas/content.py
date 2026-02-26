from pydantic import BaseModel
from typing import Optional


class WorkflowStartRequest(BaseModel):
    topic: str


class WorkflowResponse(BaseModel):
    thread_id: str
    status: str


class StateResponse(BaseModel):
    topic: Optional[str] = None
    strategy: Optional[str] = None
    draft: Optional[str] = None
    graphics: Optional[str] = None
    seo: Optional[str] = None
    is_approved: Optional[bool] = None
    status: Optional[str] = None


class ApprovalRequest(BaseModel):
    is_approved: bool
    feedback: Optional[str] = None
