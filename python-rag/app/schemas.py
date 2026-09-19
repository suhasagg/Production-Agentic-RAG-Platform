from pydantic import BaseModel,Field
from typing import Any
class DocumentIn(BaseModel):
    id:str
    title:str
    text:str
    metadata:dict[str,Any]={}
class IngestRequest(BaseModel): documents:list[DocumentIn]
class QueryRequest(BaseModel):
    question:str=Field(min_length=1,max_length=20000)
    session_id:str=Field(min_length=1,max_length=120)
    top_k:int=Field(default=8,ge=1,le=30)
class QueryResponse(BaseModel):
    answer:str
    citations:list[str]
    retrieved:int
    grounded:bool
