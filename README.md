<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./assets/hero-m-dark.svg">
  <source media="(max-width: 600px)" srcset="./assets/hero-m-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg">
  <img src="./assets/hero-light.svg" width="100%" alt="Areez Muhammed, AI engineer. What can Areez build? Four claims are kept with evidence from real projects. A fifth, 10x rockstar ninja, is struck out: no evidence.">
</picture>

I work on AI for places where a wrong answer costs something: maintenance, spares, engineering documents and company data. Calling the model is the easy part. Most of my work is everything that decides whether its answer can be trusted.

## The main project

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./assets/flagship-m-dark.svg">
  <source media="(max-width: 600px)" srcset="./assets/flagship-m-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/flagship-dark.svg">
  <img src="./assets/flagship-light.svg" width="100%" alt="Rig Maintenance Copilot as a piping diagram: a question splits into SQL lookup and manual search, evidence passes a rule check and an LLM judge, unsupported sentences drain away, and a cited answer comes out.">
</picture>

## Four more systems

<p align="center">
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/extractor-dark.svg"><img src="./assets/extractor-light.svg" width="410" alt="Document Extractor: reads scanned manuals and drawings with vision models and returns a clean parts list."></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/mdm-dark.svg"><img src="./assets/mdm-light.svg" width="410" alt="SAP Master Data Tool: AI writes the standard description, checks for duplicates, and four departments sign it off."></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/assistant-dark.svg"><img src="./assets/assistant-light.svg" width="410" alt="Website Assistant: answers from company knowledge and hands over when a person is needed."></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/importer-dark.svg"><img src="./assets/importer-light.svg" width="410" alt="Data Importer: reviews messy spreadsheets, then saves the whole batch or nothing."></picture>
</p>

These five are private company work, and the data in the drawings is made up. I'm happy to talk through how they are designed.

## What I can do, and where I did it

| Skill | Proof |
| --- | --- |
| Retrieval that finds the right page: keyword and vector search, rank fusion, pgvector | Rig Maintenance Copilot, Website Assistant |
| Stopping made-up answers: sentence citations, rule checks, LLM judges, test question sets | Rig Maintenance Copilot |
| Reading documents: vision models, OCR, engineering drawings, tables | Document Extractor, Rig Maintenance Copilot |
| Choosing the right model for each job, with fallbacks | Document Extractor |
| Controlling AI cost: spend limits, semantic caching | Rig Maintenance Copilot, SAP Master Data Tool |
| Keeping people in control: reviews, approvals, handover | SAP Master Data Tool, Website Assistant, Data Importer |
| Shipping it: Python, FastAPI, TypeScript, React, Next.js, PostgreSQL, Azure, Docker | Across these projects |

## Code you can open

Smaller public demos of the same ideas. The first two use simulated models and tools.

- [LLM Reliability Eval Harness](https://github.com/areezmuhammed/LLM-Reliability-Eval-Harness) scores a model's answers and blocks a release that got worse.
- [MCP Gateway for Regulated Tools](https://github.com/areezmuhammed/MCP-gateway-regulated-tools) decides which tools an AI agent may use, and records every attempt.
- [AI Coding Agent Sandbox](https://github.com/areezmuhammed/AI-coding-agent-sandbox) proposes a code change, waits for approval, then tests it safely.
- [NHS Drug Interaction RAG](https://github.com/areezmuhammed/RAG-NHS) is a learning project that checks drug interactions against source documents using a local model.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./assets/drill-m-dark.svg">
  <source media="(max-width: 600px)" srcset="./assets/drill-m-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/drill-dark.svg">
  <img src="./assets/drill-light.svg" width="100%" alt="Drill log: GitHub contributions over the last 12 months, one bore hole per week, updated daily.">
</picture>

## Get in touch

I'm interested in AI engineer, applied AI and forward-deployed roles. [Message me on LinkedIn](https://www.linkedin.com/in/areez-muhammed-841500224/).
