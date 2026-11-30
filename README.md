<!-- Banner -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0B1426,60:13233F,100:B38D3A&height=210&section=header&text=Rodrigo%20Fabr%C3%ADcio%20Velozo&fontSize=44&fontColor=F7F4EC&fontAlignY=36&desc=Founder%20%26%20Applied%20AI%20Engineer%20%40%20JURISCAN&descSize=18&descAlignY=56&animation=fadeIn" width="100%" alt="Rodrigo Fabrício Velozo — Founder & Applied AI Engineer @ JURISCAN" />
</p>

<!-- Typing line -->
<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=20&duration=3000&pause=900&color=D8B25A&center=true&vCenter=true&width=640&lines=AI+over+Brazilian+court+data;60+DataJud%2FCNJ+indices%2C+one+engine;LLM+case+reading+%2B+explained+scoring;Python+%C2%B7+FastAPI+%C2%B7+Celery+%C2%B7+Next.js" alt="AI over Brazilian court data" />
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/rodrigo-fabricio-velozo-63256b37b"><img src="https://img.shields.io/badge/LinkedIn-0B1426?style=for-the-badge&logo=linkedin&logoColor=D8B25A" alt="LinkedIn" /></a>
  <a href="https://www.juriscan.com.br"><img src="https://img.shields.io/badge/juriscan.com.br-0B1426?style=for-the-badge&logo=googlechrome&logoColor=D8B25A" alt="JURISCAN website" /></a>
  <img src="https://img.shields.io/badge/Bras%C3%ADlia%2C%20Brazil-0B1426?style=for-the-badge&logo=googlemaps&logoColor=D8B25A" alt="Brasília, Brazil" /></p>

---

## About me

I build AI systems over Brazilian court data.

I'm the founder of **[JURISCAN](https://www.juriscan.com.br)**, an intelligence platform for court-ordered government debts (*precatórios* and RPVs). The engine reads **60 public DataJud/CNJ indices** (27 state courts, 6 federal, 24 labor and 3 superior courts), cross-matches each case with the buyer's investment thesis, uses an LLM to read the case and delivers a **score with its factors explained**, through a CRM, exports or a REST API.

I designed and built it end to end: data pipeline, AI layer, backend, frontend, billing and deploy.

> 🇧🇷 Fundador e engenheiro de IA da JURISCAN: inteligência sobre precatórios e RPVs com dados oficiais do CNJ.

## What I work on

| | |
|---|---|
| 🤖 **Applied AI / LLMs** | LLM reading of legal cases, structured extraction, explainable scoring, drafting assistant (JURIS IA) |
| 🔁 **Data pipelines** | Ingestion from public court sources, deduplication ("one case, one read"), cross-matching, field-level traceability |
| ⚙️ **Backend & APIs** | Python, FastAPI, Celery workers, PostgreSQL, Redis, auditable REST APIs |
| 🔐 **Security by design** | LGPD (Brazil's GDPR), least privilege, audit trails, secrets out of git |

## How JURISCAN works

```mermaid
flowchart LR
    A["Sources<br/>DataJud/CNJ (60 indices)<br/>official precatório lists<br/>case movements"] --> B["1 · Capture<br/>buyer thesis filters<br/>class & phase<br/>one case, one read"]
    B --> C["2 · Cross-match<br/>debtor entity<br/>creditor & lawyer<br/>thesis criteria"]
    C --> D["3 · Intelligence<br/>LLM case reading<br/>explained score<br/>maturity curve<br/>value calculator"]
    D --> E["4 · Delivery<br/>CRM pipeline<br/>exports · REST API<br/>alerts"]
```

Every field keeps its **origin**, is **checkable**, and has **history**. In legal work, a number without a source is worthless.

## Tech stack

<p align="center">
  <b>AI & Backend</b><br/><br/>
  <img src="https://skillicons.dev/icons?i=python,fastapi,postgres,redis&theme=dark" alt="Python, FastAPI, PostgreSQL, Redis" />
  <br/>
  <img src="https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white" alt="Celery" />
  <img src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white" alt="SQLAlchemy" />
  <img src="https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white" alt="Pydantic" />
  <img src="https://img.shields.io/badge/LLM%20APIs-0B1426?style=for-the-badge&logo=anthropic&logoColor=D8B25A" alt="LLM APIs" />
</p>

<p align="center">
  <b>Frontend</b><br/><br/>
  <img src="https://skillicons.dev/icons?i=nextjs,react,ts,tailwind&theme=dark" alt="Next.js, React, TypeScript, Tailwind" />
</p>

<p align="center">
  <b>Infra & Tools</b><br/><br/>
  <img src="https://skillicons.dev/icons?i=docker,linux,git,github,vscode&theme=dark" alt="Docker, Linux, Git, GitHub, VS Code" />
  <br/>
  <img src="https://img.shields.io/badge/Railway-0B0D0E?style=for-the-badge&logo=railway&logoColor=white" alt="Railway" />
</p>

## Featured

<p align="center">
  <a href="https://github.com/RodrinexusIA/juriscan"><b>🏛️ juriscan</b></a>: public showcase of the JURISCAN engine.<br/>
  <sub>The product code is private to protect IP and personal data.</sub>
</p>

<p align="center">
  <img src="./assets/juriscan-dashboard.png" alt="JURISCAN dashboard: capture volume and operational metrics" width="780" />
</p>

## Now

- ✍️ Writing in public about AI over legal data on [LinkedIn](https://www.linkedin.com/in/rodrigo-fabricio-velozo-63256b37b)
- 🧪 Building open tools on public Brazilian court data
- 🇺🇸 Practicing English every day (feedback welcome)

<!-- Footer -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:B38D3A,40:13233F,100:0B1426&height=120&section=footer" width="100%" alt="" />
</p>
