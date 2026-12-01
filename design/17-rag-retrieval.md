# Design 17: a retrieval service for RAG

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- Let internal assistants answer from 10 million company documents, respecting each user's document permissions.
- Retrieval under 200 ms p95; new or changed documents searchable within 15 minutes.
- Out of scope: the model that writes the answer (designs 01 and 16).

## Numbers

| Item | Working |
| --- | --- |
| Chunks | 10 million docs x 10 chunks = 100 million chunks |
| Vector size | 1,024 dimensions x 4 bytes = 4 KB, so 400 GB of raw vectors |
| Compressed index (assumed 8x with quantisation) | about 50 GB, fits in memory on a few nodes |
| Queries | 200 per second at peak |

## Design

- Ingest: connectors pull changes, split documents into chunks, embed in batches on GPUs, write vectors plus metadata (doc id, ACL groups, updated time).
- Store: a vector index (OpenSearch k-NN, pgvector or a vector database; choice not checked) sharded by hash, replicated.
- Query: embed the question, hybrid search (vector plus keyword), filter by the user's groups inside the search, re-rank the top 50, return the top 5 with sources.
- Permissions: filtering happens before results leave the service; the model never sees chunks the user cannot read.
- Freshness: change events trigger re-embedding; deletes remove chunks right away.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| ACL out of date | User sees a document they lost access to | Sync groups often, check ACL at read time for sensitive sources |
| Embedding model change | Old and new vectors not comparable | Re-index into a new index, switch with an alias |
| Hot shard | Slow queries | Even sharding, replicas |
| Poor answers | Users stop trusting it | Evaluation set, track retrieval hit rate |

## Trade-offs

Pre-filtering by ACL (correct, can slow search) versus post-filtering (fast, may return too few results); chunk size (precision versus context); managed vector store versus self-hosted.

## Spoken-review checklist

- [ ] Index size maths
- [ ] Permissions enforced in retrieval
- [ ] Freshness and deletes
- [ ] Re-indexing plan when the embedding model changes

## Free on the M1

pgvector in kind with a small CPU embedding model (not checked for arm64).

## Sources

- pgvector README, OpenSearch k-NN docs: not opened this cycle, not checked.
