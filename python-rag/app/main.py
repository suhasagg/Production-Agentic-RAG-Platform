import time
from fastapi import FastAPI,Depends,Header
from sqlalchemy.ext.asyncio import AsyncSession
from prometheus_client import Counter,Histogram,make_asgi_app
from .database import init_db,get_db
from .schemas import IngestRequest,QueryRequest,QueryResponse
from .ingestion import ingest
from .pipeline import answer
REQ=Counter("rag_requests_total","RAG requests",["operation"])
LAT=Histogram("rag_request_seconds","RAG latency",["operation"])
app=FastAPI(title="Production Agentic RAG Platform",version="1.0.0")
app.mount("/metrics",make_asgi_app())
@app.on_event("startup")
async def startup():await init_db()
@app.get("/health")
async def health():return {"status":"ok"}
@app.post("/v1/documents")
async def documents(req:IngestRequest,x_tenant_id:str=Header(...),db:AsyncSession=Depends(get_db)):
    REQ.labels("ingest").inc();return {"chunks_ingested":await ingest(db,x_tenant_id,req.documents)}
@app.post("/v1/query",response_model=QueryResponse)
async def query(req:QueryRequest,x_tenant_id:str=Header(...),db:AsyncSession=Depends(get_db)):
    REQ.labels("query").inc();t=time.perf_counter()
    try:return await answer(db,x_tenant_id,req.session_id,req.question,req.top_k)
    finally:LAT.labels("query").observe(time.perf_counter()-t)
