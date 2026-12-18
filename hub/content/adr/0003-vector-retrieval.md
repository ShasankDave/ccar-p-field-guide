# ADR 0003: Use vector search with ten passages, and skip hybrid for now

- Status: example, for a made-up payment company
- Date: 2026-12-18
- Area: rag

## Context

Agents answer policy questions from a few hundred documentation sections that change weekly. Answers are sometimes confident and wrong. We didn't know whether search or the model was at fault.

## What matters

- Find at least 80% of the needed passages.
- Keep the context short enough to read and to pay for.
- Trace any answer back to its passages.

## Options

| Option | Passages found, % | Tokens per question |
| --- | --- | --- |
| Vector, top 5 | {{rag|Vector, top 5|recall}} | {{rag|Vector, top 5|tokens}} |
| Vector, top 10 | {{rag|Vector, top 10|recall}} | {{rag|Vector, top 10|tokens}} |
| Hybrid, top 10 | {{rag|Hybrid, top 10|recall}} | {{rag|Hybrid, top 10|tokens}} |
| Vector, top 10, summaries | {{rag|Vector, top 10, summaries|recall}} | {{rag|Vector, top 10, summaries|tokens}} |
| Whole corpus | {{rag|Whole corpus|recall}} | {{rag|Whole corpus|tokens}} |

## Decision

We use vector search and send ten passages. Hybrid search didn't find more on our labelled questions and sent far more text.

Adding a summary to each chunk scored a few points higher. With 100 questions that can be luck, so we'll test it on 400 before we pay to build and maintain the summaries.

## Consequences

- Good: one index and one knob.
- Bad: about one needed passage in six is still missing. The agent has to say when it can't find something.
- Bad: searches for exact codes may suffer. We log them.

## How we'll check

- Recall on the labelled set at every index build.
- A weekly sample of "can't find that" answers.

## Evidence to keep

- Index, chunking and embedding versions.
- Passage IDs sent with each answer.
- Labelled questions and who labelled them.

## Revisit when

- The labelled set reaches 400 questions.
- More than 10% of searches are for codes or clause numbers.
- We can test a neural embedding model or a reranker.
