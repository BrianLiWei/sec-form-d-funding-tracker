#!/usr/bin/env node
/**
 * Fetch newly funded US operating startups from SEC EDGAR Form D via Apify (zero dependencies).
 * Requires APIFY_TOKEN in the environment. Never prints or logs the token.
 */
import { writeFileSync } from 'node:fs';

const ENDPOINT =
  'https://api.apify.com/v2/acts/open-registry-labs~sec-form-d-startup-leads/run-sync-get-dataset-items';

const CSV_FIELDS = [
  'filingDate',
  'companyName',
  'industryGroup',
  'totalAmountSoldUsd',
  'totalOfferingAmountUsd',
  'totalInvestors',
  'state',
  'city',
  'phoneNumber',
  'primaryExecutiveName',
  'primaryExecutiveTitle',
  'withinFiveYears',
  'leadScore',
  'edgarFilingUrl',
];

function parseArgs(argv) {
  const opts = {
    lookbackDays: 7,
    minAmountSoldUsd: 250000,
    equityOnly: false,
    excludePooledInvestmentFunds: true,
    includeAmendments: false,
    maxResults: 25,
    csv: 'sec_form_d_leads.csv',
    md: 'sec_form_d_digest.md',
  };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    const next = () => argv[++i];
    if (arg === '--lookback-days') opts.lookbackDays = Number(next());
    else if (arg === '--query') opts.query = next();
    else if (arg === '--states') opts.states = next().split(',').map((s) => s.trim()).filter(Boolean);
    else if (arg === '--industries') opts.industryGroups = next().split(',').map((s) => s.trim()).filter(Boolean);
    else if (arg === '--min-sold') opts.minAmountSoldUsd = Number(next());
    else if (arg === '--equity-only') opts.equityOnly = true;
    else if (arg === '--include-funds') opts.excludePooledInvestmentFunds = false;
    else if (arg === '--include-amendments') opts.includeAmendments = true;
    else if (arg === '--max-results') opts.maxResults = Number(next());
    else if (arg === '--csv') opts.csv = next();
    else if (arg === '--md') opts.md = next();
    else if (arg === '--help' || arg === '-h') {
      console.log(
        'Usage: node track_funding.mjs [--lookback-days 7] [--query TEXT] [--states CA,NY,TX] [--industries "Other Technology"] [--min-sold 250000] [--equity-only] [--max-results 25]',
      );
      process.exit(0);
    }
  }
  return opts;
}

function csvEscape(value) {
  const str = value == null ? '' : String(value);
  return /[",\n\r]/.test(str) ? `"${str.replace(/"/g, '""')}"` : str;
}

function fmtUsd(val) {
  return typeof val === 'number' ? `$${Math.round(val).toLocaleString('en-US')}` : '';
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const token = process.env.APIFY_TOKEN?.trim();
  if (!token) {
    console.error('Error: set APIFY_TOKEN in your environment.');
    process.exit(1);
  }

  const payload = {
    lookbackDays: opts.lookbackDays,
    excludePooledInvestmentFunds: opts.excludePooledInvestmentFunds,
    includeAmendments: opts.includeAmendments,
    equityOnly: opts.equityOnly,
    minAmountSoldUsd: opts.minAmountSoldUsd,
    maxResults: opts.maxResults,
  };
  if (opts.query) payload.query = opts.query;
  if (opts.states?.length) payload.states = opts.states;
  if (opts.industryGroups?.length) payload.industryGroups = opts.industryGroups;

  const res = await fetch(ENDPOINT, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json',
      Accept: 'application/json',
    },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const body = (await res.text()).slice(0, 300);
    throw new Error(`Apify API HTTP ${res.status}: ${body}`);
  }
  const items = await res.json();
  if (!Array.isArray(items)) throw new Error('Unexpected API response shape.');

  const csvLines = [CSV_FIELDS.join(',')];
  for (const item of items) {
    csvLines.push(CSV_FIELDS.map((k) => csvEscape(item[k])).join(','));
  }
  writeFileSync(opts.csv, `${csvLines.join('\n')}\n`, 'utf8');

  const now = new Date().toISOString().replace('T', ' ').slice(0, 16) + ' UTC';
  const sorted = [...items].sort((a, b) => (b.leadScore ?? 0) - (a.leadScore ?? 0));
  const mdLines = [
    `# SEC Form D Startup Funding Digest (${now})`,
    '',
    `Total operating startups: **${items.length}**`,
    '',
    '| Score | Company | Filed | Industry | Sold (USD) | State | Executive | Phone |',
    '| ---: | --- | --- | --- | ---: | --- | --- | --- |',
  ];
  for (const item of sorted) {
    const name = String(item.companyName || 'N/A').replace(/\|/g, '\\|');
    const companyCell = item.edgarFilingUrl ? `[${name}](${item.edgarFilingUrl})` : name;
    const execName = String(item.primaryExecutiveName || '').replace(/\|/g, '\\|');
    const execTitle = String(item.primaryExecutiveTitle || '').replace(/\|/g, '\\|');
    const execCell = execName && execTitle ? `${execName} (${execTitle})` : execName;
    mdLines.push(
      `| ${item.leadScore ?? ''} | ${companyCell} | ${item.filingDate ?? ''} | ${item.industryGroup ?? ''} | ${fmtUsd(item.totalAmountSoldUsd)} | ${item.state ?? ''} | ${execCell} | ${item.phoneNumber ?? ''} |`,
    );
  }
  writeFileSync(opts.md, `${mdLines.join('\n')}\n`, 'utf8');
  console.log(`Saved ${items.length} SEC Form D startup leads to ${opts.csv} and ${opts.md}`);
}

main().catch((err) => {
  console.error(err instanceof Error ? err.message : String(err));
  process.exit(1);
});
