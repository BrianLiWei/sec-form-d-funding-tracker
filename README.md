<img src="assets/icon.png" alt="SEC Form D Startup Funding Tracker" width="72" />

# SEC Form D Startup Funding Tracker (Excludes Hedge Funds & SPVs)

Track **newly funded US operating startups** within hours of their official **SEC EDGAR Form D** XML filing — complete with **raised amounts, offering sizes, investor counts, phone numbers, street addresses, CEO/executive names, and a 0–100 Lead Score**.

Powered by the [`open-registry-labs/sec-form-d-startup-leads`](https://apify.com/open-registry-labs/sec-form-d-startup-leads?utm_source=github&utm_medium=readme&utm_campaign=sec_form_d_repo&utm_content=hero_actor) Apify Actor (automatically skips `Pooled Investment Fund` hedge funds, PE funds, and SPVs so you only pay for real operating companies).

> **Free to try:** Apify includes **$5/month in free credits** (no credit card required) — enough for **~1,666 validated startup funding leads** per month (~$3.00 / 1,000 leads, down to $2.10 / 1,000 on Gold+).

---

## What's Inside

- `track_funding.py` — Zero-dependency Python 3 CLI (outputs `sec_form_d_leads.csv` + `sec_form_d_digest.md`)
- `track_funding.mjs` — Zero-dependency Node.js 22 CLI (outputs `sec_form_d_leads.csv` + `sec_form_d_digest.md`)
- `workflows/n8n-sec-form-d-startup-alerts.json` — Ready-to-import **n8n** daily startup alert workflow
- `.github/workflows/daily-funding-digest.yml` — Scheduled **GitHub Actions** digest workflow

---

## Quick Start

### 1. Get a free Apify API Token
Create a free account on [Apify](https://apify.com/open-registry-labs/sec-form-d-startup-leads?utm_source=github&utm_medium=readme&utm_campaign=sec_form_d_repo&utm_content=setup_signup), open **Settings → API & Integrations**, and export your token:

```bash
export APIFY_TOKEN="your_apify_token_here"
```

### 2. Run with Python (Zero Dependencies)

```bash
python3 track_funding.py --states CA,NY,TX --min-sold 250000 --equity-only --max-results 25
```

### 3. Run with Node.js 22 (Zero Dependencies)

```bash
node track_funding.mjs --states CA,TX --industries "Other Technology,Biotechnology" --min-sold 500000 --max-results 25
```

### 4. Import into n8n (Automated Daily Outbound Feed)

1. In n8n, choose **Workflows → Import from File**.
2. Select [`workflows/n8n-sec-form-d-startup-alerts.json`](workflows/n8n-sec-form-d-startup-alerts.json).
3. Configure `APIFY_TOKEN` and `ALERT_WEBHOOK_URL` environment variables (or Header Auth credential).
4. Activate the schedule — every weekday morning, newly funded startups with `leadScore >= 75` trigger Slack, HubSpot, Clay, or CRM webhooks.

### 5. Use with Claude / Cursor / AI Agents (MCP)

```json
{
  "mcpServers": {
    "apify-sec-form-d": {
      "type": "http",
      "url": "https://mcp.apify.com/?tools=open-registry-labs/sec-form-d-startup-leads"
    }
  }
}
```

### 6. Automate via GitHub Actions

1. Fork or clone this repository.
2. Add `APIFY_TOKEN` under **Settings → Secrets and variables → Actions**.
3. Trigger **Daily SEC Form D Funding Digest** manually or let it run weekdays at `13:30 UTC`.

---

## Sample Output Fields

| Field | Example |
| --- | --- |
| `companyName` | `ShiftIQ Corp` |
| `filingDate` | `2026-12-30` |
| `industryGroup` | `Other Technology` |
| `totalAmountSoldUsd` | `4724990` |
| `totalOfferingAmountUsd` | `6069995` |
| `totalInvestors` | `14` |
| `state` / `city` | `CA` / `SANTA MONICA` |
| `phoneNumber` | `6175384009` |
| `primaryExecutiveName` | `Brian Paul Costello` |
| `primaryExecutiveTitle` | `Chief Executive Officer` |
| `leadScore` | `100` |
| `edgarFilingUrl` | `https://www.sec.gov/Archives/edgar/...` |

---

## Tutorials, Demos & Pre-Configured Examples

- **Step-by-step Tutorial (Dev.to):** [How to Track Newly Funded US Startups Daily from SEC Form D Filings (Before Crunchbase)](https://dev.to/brianliwei/how-to-track-newly-funded-us-startups-daily-from-sec-form-d-filings-before-crunchbase-2a3p)
- **30s Video Demo (Video #2):** [YouTube Shorts (`@openregistrylabs`)](https://youtube.com/shorts/yy1k1GTmJ2A) · [X (`@BLi_SH`)](https://x.com/BLi_SH/status/2138554383671656670)
- **Free AI Agent Skill (Agensi.io):** [SEC Form D Startup Funding Leads ($0)](https://www.agensi.io/skills/sec-form-d-startup-funding-leads)
- **Glama MCP Directory:** [Healthy · TDQS A](https://glama.ai/mcp/connectors/io.github.BrianLiWei/sec-form-d-startup-leads)
- **Official MCP Registry:** `io.github.BrianLiWei/sec-form-d-startup-leads` ([Open Registry MCP Hub](https://github.com/BrianLiWei/open-registry-mcp))
- **Pre-Configured Apify Example Tasks:**
  - [Newly Funded California Tech Startups (Form D)](https://apify.com/open-registry-labs/sec-form-d-startup-leads/examples/california-tech-startup-funding-leads?utm_source=github&utm_medium=readme&utm_campaign=sec_form_d_repo&utm_content=example_ca_tech)
  - [US Biotech & Healthcare Form D Filings](https://apify.com/open-registry-labs/sec-form-d-startup-leads/examples/us-biotech-healthcare-form-d-filings?utm_source=github&utm_medium=readme&utm_campaign=sec_form_d_repo&utm_content=example_biotech)
  - [Weekly US Seed & Series A Startup Leads ($1M+)](https://apify.com/open-registry-labs/sec-form-d-startup-leads/examples/weekly-us-seed-series-a-startup-leads?utm_source=github&utm_medium=readme&utm_campaign=sec_form_d_repo&utm_content=example_seed_series_a)

---

## More Open Registry Labs Data APIs

- [SAM.gov Federal Contracts & RFP Leads (No Login)](https://apify.com/open-registry-labs/us-sam-gov-contracts?utm_source=github&utm_medium=readme&utm_campaign=sec_form_d_repo&utm_content=cross_sell_sam_gov)
- [US Building, Solar & Construction Permits (6 Metros)](https://apify.com/open-registry-labs/us-building-solar-permits?utm_source=github&utm_medium=readme&utm_campaign=sec_form_d_repo&utm_content=cross_sell_permits)
- [US Healthcare NPI Registry Leads (CMS)](https://apify.com/open-registry-labs/us-healthcare-npi-leads?utm_source=github&utm_medium=readme&utm_campaign=sec_form_d_repo&utm_content=cross_sell_npi)
- [UK Visa Sponsor Register Search](https://apify.com/open-registry-labs/uk-visa-sponsor-leads?utm_source=github&utm_medium=readme&utm_campaign=sec_form_d_repo&utm_content=cross_sell_uk_visa)

---

## License & Disclaimer

MIT License. Independent open-source wrapper calling publicly available SEC EDGAR Form D filings via Apify; not affiliated with or endorsed by the SEC.
