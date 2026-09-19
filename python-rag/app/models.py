from datetime import datetime
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import String,Text,DateTime,JSON,Integer,Index
from pgvector.sqlalchemy import Vector
from .database import Base
class Chunk(Base):
    __tablename__="rag_chunks"
    id:Mapped[str]=mapped_column(String(220),primary_key=True)
    tenant_id:Mapped[str]=mapped_column(String(100),index=True)
    document_id:Mapped[str]=mapped_column(String(160),index=True)
    title:Mapped[str]=mapped_column(String(300))
    chunk_index:Mapped[int]=mapped_column(Integer)
    content:Mapped[str]=mapped_column(Text)
    doc_metadata:Mapped[dict]=mapped_column(JSON,default=dict)
    embedding:Mapped[list]=mapped_column(Vector(1536))
    created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
    __table_args__=(Index("ix_chunk_tenant_doc","tenant_id","document_id"),)
class ChatMessage(Base):
    __tablename__="rag_chat_messages"
    id:Mapped[int]=mapped_column(primary_key=True,autoincrement=True)
    tenant_id:Mapped[str]=mapped_column(String(100),index=True)
    session_id:Mapped[str]=mapped_column(String(120),index=True)
    role:Mapped[str]=mapped_column(String(20))
    content:Mapped[str]=mapped_column(Text)
    created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
