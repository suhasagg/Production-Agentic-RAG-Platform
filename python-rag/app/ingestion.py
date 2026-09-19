from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete
from .config import settings
from .models import Chunk
from .chunking import chunk_text
client=AsyncOpenAI(api_key=settings.openai_api_key)
async def embeddings(texts:list[str])->list[list[float]]:
    r=await client.embeddings.create(model=settings.embedding_model,input=texts)
    return [x.embedding for x in r.data]
async def ingest(db:AsyncSession,tenant:str,docs)->int:
    count=0
    for d in docs:
        await db.execute(delete(Chunk).where(Chunk.tenant_id==tenant,Chunk.document_id==d.id))
        parts=chunk_text(d.text)
        if not parts:continue
        vectors=await embeddings(parts)
        for i,(part,vec) in enumerate(zip(parts,vectors)):
            db.add(Chunk(id=f"{tenant}:{d.id}#{i}",tenant_id=tenant,document_id=d.id,title=d.title,
                chunk_index=i,content=part,doc_metadata=d.metadata,embedding=vec))
            count+=1
    await db.commit()
    return count
