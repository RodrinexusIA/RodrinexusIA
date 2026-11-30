<p align="center">
  <img src="./assets/banner.svg" width="100%" alt="Rodrigo Fabrício Velozo · Founder & Applied AI Engineer @ JURISCAN" />
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/rodrigo-fabricio-velozo-63256b37b"><img src="https://img.shields.io/badge/LinkedIn-Rodrigo%20Fabr%C3%ADcio%20Velozo-0B1426?style=for-the-badge&labelColor=B38D3A" alt="LinkedIn" /></a>
  <a href="https://www.juriscan.com.br"><img src="https://img.shields.io/badge/Product-juriscan.com.br-0B1426?style=for-the-badge&labelColor=B38D3A" alt="JURISCAN" /></a>
  <a href="https://github.com/RodrinexusIA/juriscan"><img src="https://img.shields.io/badge/Showcase-juriscan-0B1426?style=for-the-badge&labelColor=B38D3A&logo=github&logoColor=white" alt="JURISCAN showcase repository" /></a>
</p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=500&size=17&duration=3200&pause=1000&color=D8B25A&center=true&vCenter=true&width=720&lines=Explainable+scoring+over+60+court+data+indices;Agents+that+plan+first+and+spend+only+after+approval;No+engine+change+ships+without+golden-set+numbers;Every+field+keeps+its+source" alt="Explainable scoring, agents with approval, golden-set evals" />
</p>

---

## About

I build AI systems over Brazilian court data, and I ship them to paying clients.

I'm the founder and only engineer of **[JURISCAN](https://www.juriscan.com.br)**, an intelligence platform for court-ordered government debts (*precatórios* and RPVs). It reads **60 public DataJud/CNJ indices** (27 state, 6 federal, 24 labor and 3 superior courts), matches each case to a buyer's investment thesis, and delivers an **explained score** through a CRM, exports and a B2B REST API.

I designed and built it end to end: data pipeline, AI layer, agents, backend, frontend, billing, security and deploy.

<table>
  <tr>
    <td align="center" width="25%"><h3>60</h3><sub>court data indices<br/>(DataJud / CNJ)</sub></td>
    <td align="center" width="25%"><h3>2,200+</h3><sub>automated tests<br/>in the backend</sub></td>
    <td align="center" width="25%"><h3>5</h3><sub>engine layers, from<br/>source to delivery</sub></td>
    <td align="center" width="25%"><h3>1</h3><sub>engineer, end to end<br/>(design to deploy)</sub></td>
  </tr>
</table>

## Platform architecture

<p align="center">
  <img src="./assets/architecture.svg" width="100%" alt="JURISCAN architecture: sources, ingestion, intelligence, agents and QA, delivery, with cross-cutting security, lineage, observability and billing" />
</p>

## Agentic operations

<p align="center">
  <img src="./assets/agentic.svg" width="100%" alt="Operator agent flow: request, read-only plan, human approval, budget-capped execution, independent audit, golden-set measurement" />
</p>

## Engineering highlights

| | Capability | What it does | Why it matters |
|---|---|---|---|
| 🎯 | **Explained score** | Ranks each case and shows the factors behind the number | Legal buyers do not act on a score they cannot audit |
| 🔮 | **Predictive engine** | Flags cases likely to be issued soon, with watchlists and alerts | Clients reach the creditor before the market does |
| 📈 | **Opportunity engine** | Conversion score 0–100 with per-factor reasons, read from case movements | Separates "the data is true" from "this deal will close" |
| 🤖 | **Operator agent** | Plain-language request to curated lot: plan, approve, run under spend caps | Agent speed with human control over cost and output |
| 🛡️ | **Independent auditor** | A separate code path re-checks every lot before delivery | The builder never grades its own work |
| 🧪 | **Golden set** | Claims from clients, official sources and staff, consolidated with evidence | Every engine change is measured before and after |
| 💬 | **JURIS IA** | LLM assistant for case reading and legal drafting | Turns raw court records into readable answers |
| 🔎 | **Natural-language search** | Portuguese queries parsed by tested rules, not guessed | The user sees exactly what was understood |

## Product

<p align="center">
  <img src="./assets/engineering.png" width="88%" alt="JURISCAN engineering overview from juriscan.com.br" />
</p>

<p align="center"><sub>Engineering section of <a href="https://www.juriscan.com.br">juriscan.com.br</a>. The product code is private to protect IP and personal data; the <a href="https://github.com/RodrinexusIA/juriscan">showcase repository</a> documents the engine.</sub></p>

## Recent engineering updates

<details open>
<summary><b>November 2026</b></summary>
<br/>

- **Golden set** for engine metrics, with client, official and staff claims (evaluation baseline)
- **Independent auditor** that blocks lot approval before any paid contact lookup
- **Opportunity engine** with conversion score and contact outcome tracking
- **Operator agent** in the admin: read-only planning, human approval, per-provider spend caps
- **New official sources** approved for TRF1, TRF3, TRF5, TJRJ, TJRS, TJBA and TJES lists
- **"Paid but not withdrawn"** triage from official payment data
- Direct links from every case to the court's own system
- New institutional site with an engineering section and published security page

</details>

## Tech stack

<p align="center">
  <b>AI & Backend</b><br/><br/>
  <img src="https://skillicons.dev/icons?i=python,fastapi,postgres,redis&theme=dark" alt="Python, FastAPI, PostgreSQL, Redis" />
  <br/>
  <img src="https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white" alt="Celery" />
  <img src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white" alt="SQLAlchemy" />
  <img src="https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white" alt="Pydantic" />
  <img src="https://img.shields.io/badge/pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" alt="pytest" />
  <img src="https://img.shields.io/badge/LLM%20APIs-0B1426?style=for-the-badge&logo=googlegemini&logoColor=D8B25A" alt="LLM APIs" />
</p>

<p align="center">
  <b>Frontend</b><br/><br/>
  <img src="https://skillicons.dev/icons?i=nextjs,react,ts,tailwind&theme=dark" alt="Next.js, React, TypeScript, Tailwind" />
</p>

<p align="center">
  <b>Infra, Observability & Tools</b><br/><br/>
  <img src="https://skillicons.dev/icons?i=docker,linux,git,github,vscode&theme=dark" alt="Docker, Linux, Git, GitHub, VS Code" />
  <br/>
  <img src="https://img.shields.io/badge/Railway-0B0D0E?style=for-the-badge&logo=railway&logoColor=white" alt="Railway" />
  <img src="https://img.shields.io/badge/Sentry-362D59?style=for-the-badge&logo=sentry&logoColor=white" alt="Sentry" />
  <img src="https://img.shields.io/badge/Claude%20Code-0B1426?style=for-the-badge&logo=anthropic&logoColor=D8B25A" alt="Claude Code" />
</p>

## How I work

- **Evidence over opinion.** A number without a source does not ship; engine changes come with before/after metrics.
- **Agents with brakes.** Plan first, spend after approval, audit with code that did not build the result.
- **Privacy by design.** LGPD, least privilege, audit trails, secrets out of git.
- **AI-assisted engineering.** I run parallel coding agents for review, audits and research, and I own every merge.

> 🇧🇷 Fundador e engenheiro de IA da JURISCAN: inteligência sobre precatórios e RPVs com dados oficiais do CNJ. Practicing English every day, feedback welcome.

<p align="center">
  <img src="./assets/footer.svg" width="100%" alt="" />
</p>
