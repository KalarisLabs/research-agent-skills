---
title: "vector-search — AI agent skill for knowledge and rag"
description: "Choose and use a vector store for research retrieval and RAG: FAISS or Chroma locally, Qdrant or Pinecone hosted or at scale."
keywords: ["vector database", "FAISS", "Chroma", "Qdrant", "Pinecone", "embeddings", "similarity search", "RAG"]
---

# `vector-search`

**Category:** [knowledge-and-rag](/skills#knowledge-and-rag) · **License:** MIT · **Version:** 1.0

**Tags:** vector database, FAISS, Chroma, Qdrant, Pinecone, embeddings, similarity search, RAG

## When to use it

Choose and use a vector store for research retrieval and RAG: FAISS or Chroma locally, Qdrant or Pinecone hosted or at scale. Use when storing embeddings, running nearest-neighbour or hybrid search, filtering by metadata, or deciding between FAISS, Chroma, Qdrant and Pinecone for a corpus of papers or data. Covers the former chroma, faiss, pinecone and qdrant-vector-search skills. Not for building the whole paper-retrieval pipeline with citations (use paper-corpus-rag) or for producing the embeddings (use sentence-transformers).

## Example requests

Ask your agent in plain language, for example:

- *"How do I set up a local Chroma DB for my paper embeddings?"*
- *"I'm building a RAG pipeline over 4,000 PDF methods sections saved in ./papers/. I chunked them into ~500-token pieces and call collection.add(documents=chunks, ids=ids) with chromadb 1.3.3, but I get 'DuplicateIDError' halfway through and my notebook loses everything on restart. How do I fix both?"*
- *"I have about 20k abstracts from our lab's literature collection and want to find the ones related to a question I type in plain English. I'd like it to run on my laptop, be free and open source, let me restrict results to papers after 2020, and not need a cloud account. What should I use and how should I set it up?"*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill vector-search

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills vector-search
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `knowledge-and-rag` category with `/plugin install knowledge-and-rag@research-agent-skills`.

## Related

- [`lamindb`](/skills/lamindb)
- [`matchms`](/skills/matchms)
- [`open-notebook`](/skills/open-notebook)
- [`sentence-transformers`](/skills/sentence-transformers)
- [`tiledbvcf`](/skills/tiledbvcf)
- [`paper-corpus-rag`](/skills/paper-corpus-rag)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/vector-search/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
