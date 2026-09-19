from sqlalchemy import select,text
from sqlalchemy.ext.asyncio import AsyncSession
from .models import Chunk
from .ingestion import embeddings
async def vector_search(db:AsyncSession,tenant:str,query:str,k:int):
    v=(await embeddings([query]))[0]
    dist=Chunk.embedding.cosine_distance(v)
    q=(select(Chunk,dist.label("distance")).where(Chunk.tenant_id==tenant).order_by(dist).limit(k))
    rows=(await db.execute(q)).all()
    return [{"id":f"{c.document_id}#{c.chunk_index}","content":c.content,"title":c.title,
             "metadata":c.doc_metadata,"score":float(1-d),"source":"vector"} for c,d in rows]
async def lexical_search(db:AsyncSession,tenant:str,query:str,k:int):
    sql=text("""
      SELECT document_id,chunk_index,title,content,doc_metadata,
             ts_rank_cd(to_tsvector('english',content),websearch_to_tsquery('english',:q)) score
      FROM rag_chunks WHERE tenant_id=:tenant
        AND to_tsvector('english',content) @@ websearch_to_tsquery('english',:q)
      ORDER BY score DESC LIMIT :k
    """)
    rows=(await db.execute(sql,{"q":query,"tenant":tenant,"k":k})).mappings().all()
    return [{"id":f"{r['document_id']}#{r['chunk_index']}","content":r["content"],"title":r["title"],
             "metadata":r["doc_metadata"],"score":float(r["score"]),"source":"lexical"} for r in rows]
def rrf(*rankings,k0=60):
    scores={};docs={}
    for ranking in rankings:
        for rank,d in enumerate(ranking,1):
            docs[d["id"]]=d;scores[d["id"]]=scores.get(d["id"],0)+1/(k0+rank)
    return [{**docs[i],"rrf_score":s} for i,s in sorted(scores.items(),key=lambda x:x[1],reverse=True)]
