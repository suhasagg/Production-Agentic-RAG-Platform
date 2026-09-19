# Evaluation

Retrieval metrics:
- Recall@K, Precision@K, MRR, nDCG
- answer-bearing-chunk recall
- tenant leakage rate (target zero)

Generation metrics:
- correctness
- groundedness / faithfulness
- citation precision and recall
- correct refusal on insufficient evidence

System metrics:
- p50/p95/p99 latency
- token and embedding cost
- cache hit rate
- ingestion/index lag
- retrieval/model failure rates

Use a golden dataset from real questions and gate changes to embeddings, chunking, prompts, models and rerankers.
