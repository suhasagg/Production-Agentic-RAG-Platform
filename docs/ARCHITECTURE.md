# Architecture

## Retrieval
Every planned query runs semantic vector retrieval and PostgreSQL lexical FTS. RRF merges rankings without assuming score calibration.

## Reranking
A separate reranker reduces context before generation. At high volume, use a dedicated cross-encoder/reranking model to reduce cost.

## Grounding and citations
The generator receives exact chunk ids. Post-generation validation rejects citations absent from the retrieved evidence.

## Multi-tenancy
Tenant filters are applied in retrieval, not merely prompts. Production should add database row-level security or separate indexes.

## Ingestion
Documents are normalized, chunked with overlap, embedded in batches and replaced by document id. Production ingestion should be asynchronous, versioned and resumable.

## Cache
Redis is included for extension. Cache keys must include tenant, corpus version, query and retrieval configuration.
