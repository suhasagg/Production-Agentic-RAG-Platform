import json
from pydantic import BaseModel,Field
from agents import Agent,Runner
from .config import settings
class QueryPlan(BaseModel):
    rewritten_query:str
    subqueries:list[str]=Field(default_factory=list)
    intent:str
class RankedIds(BaseModel): ids:list[str]
class Grounding(BaseModel):
    grounded:bool
    reason:str
planner=Agent(name="RAG Query Planner",model=settings.openai_model,output_type=QueryPlan,
 instructions="Rewrite into a retrieval-friendly query. Decompose only when useful. Resolve conversation references without inventing facts.")
reranker=Agent(name="Reranker",model=settings.openai_model,output_type=RankedIds,
 instructions="Rank candidate chunk ids by usefulness. Return only relevant exact ids.")
answerer=Agent(name="Grounded Answer Generator",model=settings.openai_model,
 instructions="Answer ONLY from evidence. Cite factual claims with exact [document#chunk] ids. If insufficient, say so. Never fabricate citations.")
grader=Agent(name="Grounding Grader",model=settings.openai_model,output_type=Grounding,
 instructions="Determine whether every material factual claim is supported by supplied evidence and citations.")
async def make_plan(question,history):
    r=await Runner.run(planner,f"History:\n{json.dumps(history)}\nQuestion:\n{question}");return r.final_output
async def rerank(question,candidates):
    compact=[{"id":x["id"],"title":x["title"],"content":x["content"][:1800]} for x in candidates]
    r=await Runner.run(reranker,f"Question:\n{question}\nCandidates:\n{json.dumps(compact)}")
    lookup={x["id"]:x for x in candidates};return [lookup[i] for i in r.final_output.ids if i in lookup]
async def generate(question,evidence,history):
    ev="\n\n".join(f"[{x['id']}] {x['content']}" for x in evidence)
    r=await Runner.run(answerer,f"Conversation:\n{json.dumps(history)}\nQuestion:{question}\n\nEvidence:\n{ev}")
    return str(r.final_output)
async def grade(answer,evidence):
    ev="\n".join(f"[{x['id']}] {x['content']}" for x in evidence)
    r=await Runner.run(grader,f"Answer:\n{answer}\nEvidence:\n{ev}");return r.final_output
