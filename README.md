# Hi, I'm Rodrigo Fabrício Velozo 👋

**Founder & AI Engineer @ [JURISCAN](https://www.juriscan.com.br)** · Brasília, Brazil

I build AI systems over Brazilian court data. JURISCAN reads **60 public DataJud/CNJ indices** (27 state courts, 6 federal, 24 labor, 3 superior courts), uses an LLM to read each case, scores it with explained factors and delivers ready-to-act opportunities to legal-credit buyers through a CRM, exports and a REST API.

I designed and built it end to end: data pipeline, AI layer, backend, frontend, billing and deploy.

🇧🇷 *Fundador e engenheiro de IA da JURISCAN — inteligência sobre precatórios e RPVs com dados oficiais do CNJ.*

---

## What I work on

- **Applied AI / LLMs in production** — LLM reading of legal cases, structured extraction, explainable scoring, document drafting assistant (JURIS IA)
- **Data pipelines at scale** — ingestion from public court sources, deduplication, cross-matching, traceability of every field to its origin
- **Backend & APIs** — Python, FastAPI, Celery workers, Postgres, Redis, auditable REST APIs
- **Security & compliance by design** — LGPD (Brazil's GDPR), least privilege, audit trails, secrets out of git

## How JURISCAN works

```mermaid
flowchart LR
    A["Sources<br/>DataJud/CNJ (60 indices)<br/>official precatório lists<br/>case movements"] --> B["1 · Capture<br/>buyer thesis filters<br/>class & phase<br/>one case, one read"]
    B --> C["2 · Cross-match<br/>debtor entity<br/>creditor & lawyer<br/>thesis criteria"]
    C --> D["3 · Intelligence<br/>LLM case reading<br/>explained score<br/>court maturity curve<br/>value calculator"]
    D --> E["4 · Delivery<br/>CRM pipeline<br/>exports · REST API<br/>alerts"]
```

Every field keeps its **origin**, is **checkable**, and has **history** — in legal work, a number without a source is worthless.

## Stack

| Area | Tools |
|---|---|
| Backend | Python 3.12 · FastAPI · Pydantic v2 · SQLAlchemy 2 · Alembic · Celery · pytest |
| Data | PostgreSQL · Redis · pandas · httpx · BeautifulSoup |
| AI | LLM APIs · structured outputs · prompt & agent workflows (Claude Code, MCP) |
| Frontend | Next.js · React · TypeScript · Tailwind · Zustand · Recharts |
| Infra | Docker · Docker Compose · Railway |

## Featured

- 🏛️ **[juriscan](https://github.com/RodrinexusIA/juriscan)** — public showcase of the JURISCAN engine (the product code is private to protect IP and personal data).

<p align="center">
  <img src="./assets/juriscan-dashboard.png" alt="JURISCAN dashboard — capture volume and operational metrics" width="780" />
</p>

## Now

- Writing in public about AI over legal data (LinkedIn)
- Building open-source tools on public Brazilian court data
- Practicing English every day — feedback welcome 🙂

## Contact

[LinkedIn](https://www.linkedin.com/in/rodrigo-fabricio-velozo-63256b37b) · [juriscan.com.br](https://www.juriscan.com.br)
