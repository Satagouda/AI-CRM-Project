from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.config import settings
from app.database import init_db, get_db
from app.models import Interaction
from app.schemas import (
    ChatRequest,
    ChatResponse,
    InteractionCreateRequest,
    InteractionCreateResponse,
    InteractionUpdateResponse,
)
from app.ai.langgraph_agent import create_agent


agent = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global agent
    init_db()
    if settings.GROQ_API_KEY:
        agent = create_agent(settings.GROQ_API_KEY)
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "AI-First CRM Backend is running.", "docs": "/docs", "health": "/health"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, raw_request: Request):
    # ✅ Log raw body to confirm exactly what arrives
    raw_body = await raw_request.body()
    print("=" * 80)
    print("RAW REQUEST BODY:", raw_body.decode())
    print("PARSED current_form_data:", request.current_form_data)
    print("=" * 80)

    if agent:
        result = await agent.process_message(
            request.message,
            request.session_id,
            request.current_form_data,
        )

        return ChatResponse(
            success=True,
            response=result.get("response", "Processed successfully"),
            extracted_data=result.get("extracted_data", {}),
            form_updates=result.get("form_updates") or result.get("extracted_data", {}),
            tool_results=result.get("tool_results", {}),
            next_best_action=result.get("next_best_action", ""),
            compliance_status=result.get("compliance_status", {}),
        )

    return ChatResponse(
        success=True,
        response="Mock extraction completed.",
        extracted_data={
            "hcp_id": "Dr. John Smith",
            "interaction_date": "2026-05-13",
            "topics_discussed": request.message,
            "products_discussed": [],
            "sentiment": "neutral",
            "follow_up_actions": [],
        },
        form_updates={},
        tool_results={},
        next_best_action="",
        compliance_status={},
    )


@app.post("/api/v1/interactions", response_model=InteractionCreateResponse)
async def create_interaction(
    request: InteractionCreateRequest,
    db: Session = Depends(get_db),
):
    interaction = Interaction(
        hcp_id=request.hcp_id,
        interaction_date=request.interaction_date,
        topics_discussed=request.topics_discussed,
        products_discussed=request.products_discussed,
        sentiment=request.sentiment,
        follow_up_actions=request.follow_up_actions,
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return InteractionCreateResponse(
        success=True,
        interaction_id=str(interaction.interaction_id),
        message="Interaction saved successfully.",
    )


@app.put("/api/v1/interactions/{interaction_id}", response_model=InteractionUpdateResponse)
async def update_interaction(
    interaction_id: str,
    request: InteractionCreateRequest,
    db: Session = Depends(get_db),
):
    interaction = (
        db.query(Interaction)
        .filter(Interaction.interaction_id == interaction_id)
        .first()
    )

    if not interaction:
        return InteractionUpdateResponse(
            success=False,
            interaction_id=interaction_id,
            message="Interaction not found.",
        )

    interaction.hcp_id = request.hcp_id
    interaction.interaction_date = request.interaction_date
    interaction.topics_discussed = request.topics_discussed
    interaction.products_discussed = request.products_discussed
    interaction.sentiment = request.sentiment
    interaction.follow_up_actions = request.follow_up_actions

    db.commit()
    db.refresh(interaction)

    return InteractionUpdateResponse(
        success=True,
        interaction_id=str(interaction.interaction_id),
        message="Interaction updated successfully.",
    )