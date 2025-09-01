Goal
- Prefer local assets for Q&A. Avoid sending large raw data to LLM. Improve interface recognition and add optional vector retrieval.

Changes
- src/utils/asset_normalizer.py: Added normalizer to flatten data flows into interface-centric rows.
- methods/db_lookup.py: Now normalizes input before searching; matches across name/sender/receiver/flow/properties/tags; produces compact samples.
- app.py: Data Mode normalizes for display; summary uses type_label; prefers flattened_interfaces_*.json if present.
- methods/build_vector_index.py: Script to build OpenAI embeddings index from flattened interfaces (JSONL + meta).
- methods/vector_rag.py: Cosine similarity against prebuilt index, returns top-k rows for downstream filtering.
- pyproject.toml: Added numpy; ijson already present.

When to use LLM
- Narrative/analytical questions: prefilter to a small set and synthesize via llm_synthesis.py.
- Do not use LLM for Data Mode (tables) and direct property/tag lookups; answer deterministically.

Large data handling
- Stream JSON with ijson for list/extract/export intents.
- For narrative: keyword prefilter to K=200; build compact context (type counts, top senders/receivers, up to N=20 examples).
- LLM token cap ~1–2k. Use local models when possible.
- Optional vector prefilter: If index present, prefilter to top-200 similar rows before db_lookup/LLM.

Vector search
- Build: python -m methods.build_vector_index --input /path/flattened.json --outdir /path
- Query: methods/vector_rag.run(query, index_dir=/path, top_k=10)

Performance & results
- Interface recognition now spans sender/receiver/properties/tags; Data Mode shows interface-centric columns; summaries group by type_label.
- Vector RAG yields fast top-k nearest interfaces for seed exploration.

Next steps
- Add synonyms/fuzzy matching; property/tag direct lookup path; graph RAG for relationship questions; cache answers by (question, data_hash).


