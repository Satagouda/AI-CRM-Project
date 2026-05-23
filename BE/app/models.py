import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.types import JSON

from app.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    interaction_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    hcp_id = Column(String(255), nullable=False)     

    interaction_date = Column(String(20), nullable=False)

    topics_discussed = Column(Text, nullable=True)

    products_discussed = Column(JSON, nullable=True)

    sentiment = Column(String(50), nullable=True)

    follow_up_actions = Column(JSON, nullable=True)

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )