import re
from .agents import make_plan,rerank,generate,grade
from .retrieval import vector_search,lexical_search,rrf
from .memory import history,append
async def answer(db,tenant,session,question,top_k=8):
    hist=await history(db,tenant,session)
    plan=await make_plan(question,hist)
    queries=[plan.rewritten_query]+plan.subqueries[:3]
    vector=[];lexical=[]
    for q in queries:
        vector.extend(await vector_search(db,tenant,q,top_k))
        lexical.extend(await lexical_search(db,tenant,q,top_k))
    fused=rrf(vector,lexical)[:max(top_k*2,10)]
    ranked=(await rerank(question,fused))[:top_k]
    draft=await generate(question,ranked,hist)
    grounding=await grade(draft,ranked)
    valid={x["id"] for x in ranked}
    cited=set(re.findall(r"\[([^\[\]]+#\d+)\]",draft))
    citations=sorted(cited & valid)
    integrity=cited<=valid
    grounded=bool(grounding.grounded and integrity and (bool(citations) or not ranked))
    if not integrity:
        draft="Evidence verification failed: generated response contained an invalid citation."
        citations=[];grounded=False
    await append(db,tenant,session,"user",question);await append(db,tenant,session,"assistant",draft)
    return {"answer":draft,"citations":citations,"retrieved":len(ranked),"grounded":grounded}
