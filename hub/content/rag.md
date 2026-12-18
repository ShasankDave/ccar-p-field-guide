title: Retrieval (RAG)
nav: RAG
pick: Vector, top 10
question: How does the right text reach the model?
stance: Measure retrieval on its own. If the passage never arrived, no prompt or model can fix the answer.
finding: Plain vector search found {{rag|Vector, top 10|recall}}% of the needed passages with {{rag|Vector, top 10|tokens}} tokens. Hybrid search, the usual advice, found {{rag|Hybrid, top 10|recall}}% and sent {{rag|Hybrid, top 10|tokens}}. Keyword search favoured the longest chunks here, and those are expensive to send.
kind: Measured
method: 232 chunks of product documentation and 100 labelled questions from an open Anthropic cookbook. Keyword search is BM25. Vectors are TF-IDF reduced with SVD, so no neural model is involved. Hybrid merges both rankings.
limits: One small, clean corpus. A neural embedding model or a reranker should do better, and neither could run here. Differences under about 10 points are within the noise of 100 questions.
portable: The index outlives the model, but embeddings tie you to the model that made them. Store the raw text and chunk IDs, so that you can rebuild.

### Start with
- Passages sent | 10 | recall under your target: 20
- Passage size | 300 to 500 tokens, cut at headings | answers span sections: add neighbours
- Labelled questions | 100, from real users | two designs differ by under 10 points: 400
- Refuse below | the score where half the matches are wrong | too many refusals on good questions

### Do you need retrieval at all?
Choose: Send the whole text when it's small, stable and cached. It's simpler, and nothing can be missed.
Switch: Retrieve when the corpus is large, changes often or has per-user permissions. Studies find no winner for every case, so test both. [lc]
Avoid: A vector database for 30 pages.
Evidence: Corpus size, how often it changes and who may read what.

### Keyword, vector or both?
Choose: Start with both and measure each one alone. Keep the simplest that meets your recall target. [ctxret]
Switch: Keep keyword search when people search for codes, names or clause numbers. Drop it if it only adds long, loosely related chunks.
Avoid: Adding a reranker before you know which passages you miss.
Evidence: Recall at your chosen depth on labelled questions, for each method.

### How do you cut documents?
Choose: Along the document's own structure, with the title and section added to each chunk. Keep sizes even.
Switch: Use smaller chunks for lookups and larger ones for reasoning. Fetch neighbours when an answer spans a break.
Avoid: A few giant chunks in the index. They win on keywords and flood the context.
Evidence: The chunking version stored with each index build.

### How many passages do you send?
Choose: The smallest number that meets your recall target. Going from 10 to 20 passages here bought {{rag|Vector, top 10|recall}} to {{rag|Vector, top 20|recall}}% recall for about two and a half times the tokens.
Switch: Send more when the model handles the noise and the question needs several sources. Some models get worse as context grows. [dbx]
Avoid: Top 5, because the tutorial said so.
Evidence: The passages sent with each answer, so that a wrong answer can be traced.

### Practices
- Score retrieval and the answer separately. | Judge only the final answer, then change the prompt.
- Filter by permission before the search. | Fetch first and ask the model to hide things.
- Let it answer "I can't find that". | Force an answer from weak matches.
- Treat retrieved text as untrusted input. | Follow instructions found in a document.
sources: ctxret lc dbx middle owasp
