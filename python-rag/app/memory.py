from sqlalchemy import select
from .models import ChatMessage
async def history(db,tenant,session,limit=10):
    q=(select(ChatMessage).where(ChatMessage.tenant_id==tenant,ChatMessage.session_id==session)
       .order_by(ChatMessage.id.desc()).limit(limit))
    rows=list((await db.scalars(q)).all());rows.reverse()
    return [{"role":x.role,"content":x.content} for x in rows]
async def append(db,tenant,session,role,content):
    db.add(ChatMessage(tenant_id=tenant,session_id=session,role=role,content=content));await db.commit()
