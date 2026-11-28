# The Shri Ram Universal School, Hyderabad (TSUS) — Knowledge Repository & A2UI 1.0 AI Concierge

An advanced, motion-rich **AI Admissions & Parent Concierge** and verified **Knowledge Repository** for **[The Shri Ram Universal School, Hyderabad](https://tsushyderabad.com/)** — architected on **A2UI 1.0 + `@macro` Components + MCP-over-HTTP + FastAPI + React + Framer Motion + GSAP + Three.js**.

## Highlights

1. **Verified Knowledge Repository (`knowledge_repo/`)**:
   - **7 structured Markdown modules** extracted directly from 187 crawled pages of `tsushyderabad.com` (School Philosophy & Story of 1-4-20, K–12 Academics & Senior Secondary Streams, Shri Differentiators & Signature Programmes, Campus Facilities & Safety/AC Transport, Signature Events & CFORE #2 Rankings, Leadership Org Chart & Career Counselling Placements, Admissions/FAQs/Careers/Contacts).
   - **88 downloaded high-resolution official images** organized across 7 folders (`knowledge_repo/images/`) with `IMAGE_CATALOG.md` and `manifest.json`, served locally from `/images/...` for guaranteed reliability and responsive aspect-ratio rendering.
   - Unified JSON snapshot (`knowledge_repo/tsus_knowledge_base.json` synced to `server/data/tsus_snapshot.json`).
   - **Interlinked Knowledge Vault (`obsidian_vault/`)** — 59 atomic Markdown notes organized across 8 department folders (`00_Core` through `07_Admissions_Awards`) with `[[Wikilinks]]`, Master MOC (`00_TSUS_Hyderabad_MOC.md`), and pre-configured graph color groups.
2. **A2UI 1.0 `@macro` Server & MCP-over-HTTP (`server/`)**:
   - 21 interactive `@macro` components including **`KnowledgeGraphCard`** (serving a live dual-mode Department Map + Force-Directed Network Knowledge Graph also exposed at `GET /api/knowledge-graph`).
   - JSON-RPC 2.0 MCP endpoint (`POST /mcp`) and strict zero-hallucination TSUS-scoped guardrails.
3. **Dribbble-Grade Motion-Rich Client (`client/`)**:
   - Minimal frosted glass layout styled in TSUS Hyderabad's official **Shri Deep Teal (`#30736d`)** & **Heritage Gold (`#c99714`)** palette.
   - Interactive Three.js spatial silk backdrop, Framer Motion fluid view transitions (`AnimatePresence`), organic morphing AI thinking orb, GSAP magnetic 3D card parallax + specular sheen, fullscreen image lightbox, interactive Leadership Org Chart, click-to-play campus YouTube films, and responsive aspect-ratio-locked imagery across Desktop, Tablet, and Mobile.

## Quick Start

```powershell
.\start.ps1
```

Then open **http://127.0.0.1:8080**.
