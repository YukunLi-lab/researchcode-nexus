"""
ResearchCode Nexus — Agents Router

Endpoints for agent execution, prompt parsing, and human-in-the-loop approvals.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import require_auth, decode_token
from app.models.database import get_session
from app.models.tables import AgentNode, PipelineRun, PipelineRunNode
from app.schemas.agent import (
    AgentExecutionRequest,
    AgentExecutionResponse,
    AgentStreamEvent,
    AgentType,
    AgentStatus,
    ResearchPromptRequest,
    ResearchPromptResponse,
    ResearchPrompt,
    ApprovalRequest,
    ApprovalResponse,
)
from app.schemas.common import SuccessResponse

router = APIRouter(prefix="/agents", tags=["Agents"])


# =============================================================================
# Prompt Parsing
# =============================================================================


@router.post("/parse-prompt", response_model=ResearchPromptResponse)
async def parse_research_prompt(
    data: ResearchPromptRequest,
    user_id: str = Depends(require_auth),
) -> ResearchPromptResponse:
    """
    Parse a natural language research prompt into structured components.

    Uses an LLM to:
    1. Classify the research domain (physics, AI, quantum, etc.)
    2. Extract scientific entities and intent
    3. Suggest which agent nodes to include in the pipeline
    4. Generate an initial pipeline graph (if requested)
    """
    from app.agents.prompt_parser import PromptParser

    parser = PromptParser()
    parsed = await parser.parse(data.prompt, user_id=user_id)

    graph = None
    if data.generate_pipeline:
        graph = await parser.generate_pipeline_graph(parsed)

    return ResearchPromptResponse(
        parsed=parsed,
        pipeline_graph=graph,
    )


# =============================================================================
# Single Agent Execution
# =============================================================================


@router.post("/execute", response_model=AgentExecutionResponse)
async def execute_agent(
    data: AgentExecutionRequest,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> AgentExecutionResponse:
    """
    Execute a single agent node synchronously (for quick testing/debugging).

    For full pipeline runs, use POST /pipelines/{id}/runs instead.
    """
    # Verify node exists
    node_result = await session.execute(
        select(AgentNode).where(AgentNode.id == data.node_id)
    )
    node = node_result.scalar_one_or_none()
    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent node {data.node_id} not found",
        )

    # Verify run exists
    run_result = await session.execute(
        select(PipelineRun).where(PipelineRun.id == data.pipeline_run_id)
    )
    run = run_result.scalar_one_or_none()
    if run is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pipeline run {data.pipeline_run_id} not found",
        )

    # Import the appropriate agent
    from app.agents import get_agent_by_type

    agent = get_agent_by_type(node.node_type)

    # Create node run record
    from datetime import datetime, timezone

    node_run = PipelineRunNode(
        run_id=data.pipeline_run_id,
        node_id=data.node_id,
        status="running",
        started_at=datetime.now(timezone.utc),
    )
    session.add(node_run)
    await session.commit()
    await session.refresh(node_run)

    try:
        result = await agent.execute(
            node_id=data.node_id,
            run_id=data.pipeline_run_id,
            input_data=data.input_data,
            config=node.config or {},
        )

        # Update node run
        node_run.status = "completed"
        node_run.completed_at = datetime.now(timezone.utc)
        node_run.output = result
        await session.commit()

        return AgentExecutionResponse(
            run_id=str(node_run.id),
            node_id=data.node_id,
            status=AgentStatus.COMPLETED,
            output=result,
            tokens_used=result.get("tokens_used"),
            duration_seconds=result.get("duration_seconds"),
        )

    except Exception as e:
        from datetime import datetime, timezone

        node_run.status = "failed"
        node_run.completed_at = datetime.now(timezone.utc)
        node_run.error_message = str(e)
        await session.commit()

        return AgentExecutionResponse(
            run_id=str(node_run.id),
            node_id=data.node_id,
            status=AgentStatus.FAILED,
            error=str(e),
        )


# =============================================================================
# Human-in-the-Loop Approval
# =============================================================================


@router.post("/approvals", response_model=SuccessResponse)
async def submit_approval(
    data: ApprovalRequest,
    user_id: str = Depends(require_auth),
) -> SuccessResponse:
    """
    Submit a human approval decision at an agent gate.

    The agent will be waiting for this approval before continuing.
    """
    from app.services.approval_service import get_approval_service

    approval_service = get_approval_service()
    await approval_service.submit(
        request_id=f"{data.run_id}:{data.node_id}",
        user_id=user_id,
        approved=data.approved,
        modifications=data.modifications,
        comment=data.comment,
    )

    return SuccessResponse(
        message="Approval submitted",
        data={"request_id": data.run_id + ":" + data.node_id},
    )


# =============================================================================
# WebSocket: Agent Streaming
# =============================================================================


class ConnectionManager:
    """Manages WebSocket connections for agent streaming."""

    def __init__(self) -> None:
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, run_id: str) -> None:
        await websocket.accept()
        self.active_connections[run_id] = websocket

    def disconnect(self, run_id: str) -> None:
        self.active_connections.pop(run_id, None)

    async def send_event(self, run_id: str, event: AgentStreamEvent) -> None:
        if run_id in self.active_connections:
            await self.active_connections[run_id].send_json(event.model_dump())


manager = ConnectionManager()


@router.websocket("/ws/{run_id}")
async def agent_stream_websocket(websocket: WebSocket, run_id: str) -> None:
    """
    WebSocket endpoint for streaming agent output.

    Clients connect and receive real-time events:
    - token: LLM token stream
    - status: Agent status changes
    - progress: Progress updates
    - approval_required: Human approval needed
    - complete: Execution completed
    - error: Execution failed
    """
    await manager.connect(websocket, run_id)
    try:
        # Send initial connection confirmation
        await manager.send_event(
            run_id,
            AgentStreamEvent(
                event_type="status",
                data={"status": "connected", "run_id": run_id},
            ),
        )

        # Keep connection alive and forward agent events
        while True:
            # Receive messages from client (e.g., approvals)
            data = await websocket.receive_json()

            if data.get("type") == "approval":
                await manager.send_event(
                    run_id,
                    AgentStreamEvent(
                        event_type="complete",
                        data={"approved": True, "message": "Approval received"},
                    ),
                )

    except WebSocketDisconnect:
        manager.disconnect(run_id)
    except Exception:
        manager.disconnect(run_id)
