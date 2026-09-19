import json,os,httpx
base=os.getenv("RAG_API","http://localhost:8000");tenant="eval"
httpx.post(base+"/v1/documents",headers={"X-Tenant-Id":tenant},json={"documents":[{
 "id":"refund-policy","title":"Refund Policy",
 "text":"Refunds above $500 require manager approval. Refunds must be requested within 30 days.",
 "metadata":{"source":"policy"}}]},timeout=60).raise_for_status()
cases=json.load(open("dataset.json"));passed=0
for c in cases:
 r=httpx.post(base+"/v1/query",headers={"X-Tenant-Id":tenant},
   json={"question":c["question"],"session_id":"eval-"+c["id"]},timeout=180)
 r.raise_for_status();x=r.json()
 ok=all(t.lower() in x["answer"].lower() for t in c.get("required_terms",[]))
 if "expected_citation" in c:ok=ok and c["expected_citation"] in x["citations"]
 if c.get("should_be_grounded") is False:ok=ok and not x["grounded"]
 print("PASS" if ok else "FAIL",c["id"],x);passed+=int(ok)
print(f"{passed}/{len(cases)} passed");raise SystemExit(0 if passed==len(cases) else 1)
