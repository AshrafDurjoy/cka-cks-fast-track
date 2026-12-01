# UK (London) pay for infrastructure, platform, SRE, cloud security and AI-platform engineers

Research date: 2026-12-01. Written for a personal career plan. Engineer profile: enterprise AWS Cloud Foundation (landing zones, Control Tower, SCPs, Terraform, networking, CI/CD, guardrails, cost).

Status key used on every figure:
- checked = I opened the page or API response and saw the figure.
- snippet only = not used in this report (nothing here relies on search snippets).
- not found = looked, could not get a number. Listed under gaps.

## 0. How to read this report

- Base vs total: ITJobsWatch and job-ad figures are BASE salary or day rate as advertised. Levels.fyi figures are TOTAL comp (base + annualised stock + bonus), reported in USD.
- Currency: every Levels.fyi number is USD. I have NOT converted them. As a rough guide only, GBP is worth about 1.25 to 1.35 USD in recent years, so divide by roughly 1.3 for a ballpark. I did not verify the 2026-12-01 exchange rate. Treat conversions as indicative.
- Levels.fyi page summaries do not show the sample size per level. Sample size: not shown (marked "n not shown"). Several London company pages clearly rest on a handful of reports (for example Optiver shows three levels, Citadel shows one level). Treat all as small.
- Level naming: Levels.fyi pages I opened are the "Software Engineer" title in Greater London. They are not infrastructure-specific. Infra and SRE roles at a given level usually pay close to SWE at the same level at big tech, but I have not verified this for London. The Google London SRE page returned no data.
- All sources are dated 2026-12-01 (snapshot day) unless stated.

## 1. Permanent market (ITJobsWatch, London, advertised salaries)

Source type: ITJobsWatch aggregates salaries quoted in job adverts in the 6 months to 1 December 2026. Biases: advertised bands, not offers; agency ads inflate and deflate ranges; many ads show no salary (so "number of salaries quoted" is the real sample); heavy weighting to agency and enterprise roles; top-of-market employers (AI labs, trading firms) mostly do not advertise through these channels.

| Role (London, perm) | Median base | P10 | P25 | P75 | P90 | Salaries quoted (n) | Status | URL |
|---|---|---|---|---|---|---|---|---|
| Platform Engineer | GBP 87,500 | 50,400 | 72,500 | 100,000 | 115,000 | 109 | checked | https://www.itjobswatch.co.uk/jobs/london/platform%20engineer.do |
| DevOps Engineer | GBP 85,000 | 50,000 | 66,250 | 95,000 | 106,250 | 134 | checked | https://www.itjobswatch.co.uk/jobs/london/devops%20engineer.do |
| Site Reliability Engineer | GBP 80,000 | 45,750 | 62,500 | 99,375 | 100,000 | 35 (small) | checked | https://www.itjobswatch.co.uk/jobs/london/site%20reliability%20engineer.do |
| Cloud Security Engineer | GBP 77,500 | n/a | 71,250 | not captured | not captured | 6 (tiny, do not rely) | checked | https://www.itjobswatch.co.uk/jobs/london/cloud%20security%20engineer.do |
| Cloud Engineer | GBP 77,500 | 53,750 | not captured | not captured | not captured | 167 | checked | https://www.itjobswatch.co.uk/jobs/london/cloud%20engineer.do |
| Cloud Architect | GBP 100,000 | 75,046 | not captured | not captured | not captured | 70 | checked | https://www.itjobswatch.co.uk/jobs/london/cloud%20architect.do |
| Principal DevOps Engineer | GBP 102,500 | n/a | 98,xxx (truncated in my parse) | not captured | not captured | 7 (tiny) | checked | https://www.itjobswatch.co.uk/jobs/london/principal%20devops%20engineer.do |
| Skill tag: Terraform | GBP 87,500 | 56,625 | not captured | not captured | not captured | 524 | checked | https://www.itjobswatch.co.uk/jobs/london/terraform.do |
| Skill tag: AWS | GBP 87,500 | 53,750 | not captured | not captured | not captured | 1,300 | checked | https://www.itjobswatch.co.uk/jobs/london/aws.do |
| Skill tag: Kubernetes | GBP 85,000 | 56,375 | not captured | not captured | not captured | 366 | checked | https://www.itjobswatch.co.uk/jobs/london/kubernetes.do |
| All permanent IT roles in London (baseline) | GBP 75,000 | 40,000 | 55,000 | 100,000 | not captured | 14,778 | checked | https://www.itjobswatch.co.uk/jobs/london/platform%20engineer.do (comparison table) |

Year-on-year (same 6-month window), Platform Engineer London median: GBP 87,500 now, 75,000 in 2025, 87,500 in 2024 (n 109, 73, 113). SRE London median: 80,000 now, 85,000 in 2025, 100,000 in 2024 (n 35, 15, 53). Cloud Security London median: 77,500 now, 80,750 in 2025, 90,000 in 2024 (n 6, 6, 24). The 2024 to 2026 trend is flat to down for SRE and cloud security, flat for platform.

Reading: the advertised mass market for infra/platform/SRE in London is GBP 70k to 100k base. The 90th percentile is only GBP 100k to 115k. Six-figure-plus pay is outside this data set.

### 1a. Enterprise (banks, insurers, fintech) specifically

ITJobsWatch does not split by employer type, so the table above is the blended market (agencies, banks, insurers, consultancies, scale-ups).

Levels.fyi London, Software Engineer title, TOTAL comp in USD, self-reported, n not shown, 2026-12-01, all checked:

| Employer | Headline median TC | By level (median TC, USD) | URL |
|---|---|---|---|
| JPMorgan Chase | USD 160,000 | 502: 108,566; 601: 130,906; 602: 169,096; 603: 206,134; 604: 333,250; 605: 623,333 | https://www.levels.fyi/companies/jpmorgan-chase/salaries/software-engineer/locations/greater-london-england-united-kingdom |
| Goldman Sachs | USD 145,000 | Analyst 109,997; Associate 147,909; VP 221,535; MD 174,222 (MD is below VP, which signals a tiny MD sample) | https://www.levels.fyi/companies/goldman-sachs/salaries/software-engineer/locations/greater-london-england-united-kingdom |
| Barclays | USD 60,511 | BA1 56,342; BA2 41,837; BA3 47,627; BA4 59,502; BA5 107,815; VP 170,958; BA7 250,309 (non-monotonic, tiny samples, likely mixed locations or India-style grades) | https://www.levels.fyi/companies/barclays/salaries/software-engineer/locations/greater-london-england-united-kingdom |
| Revolut (fintech) | USD 119,920 | Middle SWE 115,406; Senior SWE 131,689 | https://www.levels.fyi/companies/revolut/salaries/software-engineer/locations/greater-london-england-united-kingdom |

Reading: a London senior (JPM 603/VP-equivalent) is roughly USD 200k TC, about GBP 150k to 160k. Only the top bank grades (JPM 604 and above, bank ED/MD) break USD 330k. Insurers: no data obtained (see gaps).

## 2. Contractor day rates (London)

Source: ITJobsWatch contract pages, daily rates quoted in ads, 6 months to 1 December 2026. Biases: advertised rates, not achieved rates; many ads say "up to" or are agency-capped; inside-IR35 rates are shown as day rates and are not comparable to take-home; the top end of the market (direct-engaged niche contractors, bank programme roles) is under-advertised.

| Role (London, contract) | Median day rate | P10 | P25 | P75 | P90 | Rates quoted (n) | Status | URL |
|---|---|---|---|---|---|---|---|---|
| Platform Engineer | GBP 550 | 401 | 488 | 663 | 779 | 205 | checked | https://www.itjobswatch.co.uk/contracts/london/platform%20engineer.do |
| DevOps Engineer | GBP 545 | 406 | 475 | 627 | not captured | 389 | checked | https://www.itjobswatch.co.uk/contracts/london/devops%20engineer.do |
| Site Reliability Engineer | GBP 540 | 407 | 450 | not captured | not captured | 28 (small) | checked | https://www.itjobswatch.co.uk/contracts/london/site%20reliability%20engineer.do |
| Cloud Engineer | GBP 525 | 394 | not captured | not captured | not captured | 204 | checked | https://www.itjobswatch.co.uk/contracts/london/cloud%20engineer.do |
| Cloud Security Engineer | GBP 545 | 453 | not captured | not captured | not captured | 12 (tiny) | checked | https://www.itjobswatch.co.uk/contracts/london/cloud%20security%20engineer.do |
| Skill tag: Terraform | GBP 550 | 413 | not captured | not captured | not captured | 1,097 | checked | https://www.itjobswatch.co.uk/contracts/london/terraform.do |
| Skill tag: AWS | GBP 575 | 413 | not captured | not captured | not captured | 2,094 | checked | https://www.itjobswatch.co.uk/contracts/london/aws.do |
| Skill tag: Kubernetes | GBP 565 | 406 | not captured | not captured | not captured | 905 | checked | https://www.itjobswatch.co.uk/contracts/london/kubernetes.do |

Trend: Platform Engineer contract median GBP 550 (2026), 550 (2025), 625 (2024). SRE: 540, 625, 700 (n 28, 41, 35). DevOps: 545, 525, 610. Day rates have fallen about 10 to 20 percent from 2024 for platform and SRE and have not recovered.

Reading: the contract median is about GBP 540 to 575 per day, P90 about GBP 780 for platform. At 220 billable days a GBP 550 rate is about GBP 121k gross revenue, before IR35, umbrella, downtime and no pension or holiday. That is not obviously better than a GBP 100k to 115k permanent job plus bonus and pension. Contracting only clearly wins at P90 or above (GBP 750+).

## 3. Big tech London (Google, Meta, Amazon, Microsoft)

Source: Levels.fyi, Software Engineer title, Greater London, TOTAL comp in USD (base + annualised stock + bonus), self-reported with offer-letter verification claimed by the site, n not shown, 2026-12-01. Status: checked for all (page opened, tables seen).

| Level (company ladder) | Google | Meta | Amazon | Microsoft |
|---|---|---|---|---|
| Entry | L3: 202,953 | E3: 195,803 | L4: 188,844 | 59: 164,497 |
| Mid | L4: 337,803 | E4: 294,633 | L5: 273,524 | 62: 209,815 |
| Senior | L5: 430,651 | E5: 440,611 | L6: 383,847 | 63: 235,567 to 64: 265,915 |
| Staff | L6: 600,125 | E6: 690,964 | L7: 605,413 | 66: 390,667 to 67: 580,111 |
| Headline median (all levels) | 342,520 | 410,000 | 277,000 | 232,500 |

URLs:
- https://www.levels.fyi/companies/google/salaries/software-engineer/locations/greater-london-england-united-kingdom
- https://www.levels.fyi/companies/meta/salaries/software-engineer/locations/greater-london-england-united-kingdom
- https://www.levels.fyi/companies/amazon/salaries/software-engineer/locations/greater-london-england-united-kingdom
- https://www.levels.fyi/companies/microsoft/salaries/software-engineer/locations/greater-london-england-united-kingdom

Caveats: USD, not GBP. Google L7+ (USD 975k to 2.4m) and Meta E7+ (USD 1.4m to 4.4m) medians come from very few reports and should be treated as anecdotes. Microsoft level mapping to "senior" is my inference (Levels.fyi labels not shown in what I read). Google SRE London page returned no data, so SRE-specific big tech London pay is not verified. Stock values reflect grant-time valuations and can swing a lot. Survivor and self-report bias: people who get high offers post them.

Rough GBP indicator for a senior (about 5 to 8 years): Google L5 and Meta E5 around USD 430k to 440k, so roughly GBP 330k to 340k at 1.3. Amazon L6 about USD 384k, about GBP 295k. Microsoft 63 to 64 about USD 236k to 266k, about GBP 180k to 205k.

## 4. AI labs and neoclouds in London

### 4a. Official job ads (base salary ranges, checked via the employers' public job-board APIs which return the same content as the live ad)

| Employer | Role | Level hint | Base range | Equity | Status | URL |
|---|---|---|---|---|---|---|
| Anthropic | Staff Infrastructure Engineer, Cluster Infrastructure (London) | Staff | GBP 325,000 to 485,000 | Offered separately, not quantified in ad | checked | https://job-boards.greenhouse.io/anthropic/jobs/5211297008 |
| Anthropic | Staff Software Engineer, Infrastructure (Distributed Systems) (London) | Staff | GBP 325,000 to 390,000 | same | checked | https://job-boards.greenhouse.io/anthropic/jobs/5387083008 |
| Anthropic | Staff+ Software Engineer, Safeguards Infrastructure (London) | Staff+ | GBP 325,000 to 395,000 | same | checked | https://job-boards.greenhouse.io/anthropic/jobs/5074908008 |
| Anthropic | Staff Software Security Engineer (London) | Staff | GBP 255,000 to 325,000 | same | checked | https://job-boards.greenhouse.io/anthropic/jobs/5022845008 |
| Anthropic | Staff+ SWE, Platform Connectivity (London or San Francisco) | Staff+ | USD 405,000 to 485,000 (US currency band on a London-listed ad; do not read as GBP) | same | checked | https://job-boards.greenhouse.io/anthropic/jobs/5394948008 |
| OpenAI | Software Engineer, ChatGPT Infrastructure (London) | not stated | GBP 194,000 to 280,000 | "Offers Equity" | checked | https://jobs.ashbyhq.com/openai/621bb104-9daa-4c9e-949a-03d5730334e8 |
| OpenAI | Software Engineer, Model Deployment, ChatGPT Engineering (London) | not stated | GBP 194,000 to 280,000 | none stated | checked | https://jobs.ashbyhq.com/openai/f8b84ae5-743b-41c9-8432-02dff9993d6b |
| OpenAI | Software Engineer, Cloud Infrastructure (London) and Platform Systems (London), Network Engineer (London) | not stated | London ad shows no pay range. San Francisco equivalents: Cloud Infra USD 230k to 490k, Platform Systems USD 380k to 500k, Network Engineer USD 347k to 510k (base, plus equity) | Offers Equity | checked (SF ranges only, London blank) | https://jobs.ashbyhq.com/openai/29c2c171-fb63-4985-9ac5-229b2ff5ced6 |

Date: ads were live and updated on or just before 2026-11-30 (Anthropic updated_at 2026-11-30; OpenAI ChatGPT Infrastructure London published 2026-07-28). Base only. Anthropic equity and OpenAI equity (PPU or similar) are material and not in the ad.

Reading: AI lab London infra base pay starts around GBP 195k (OpenAI) and GBP 325k+ for Anthropic staff-level infra. These are explicit top-of-market numbers, but they are for staff-level roles and hard-to-pass bars (distributed systems, GPU clusters, large-scale Kubernetes), not for enterprise landing zone experience.

### 4b. Levels.fyi London SWE total comp (USD, checked, n not shown)

| Employer | Headline median TC | By level | URL |
|---|---|---|---|
| OpenAI | USD 835,000 | L2 249,423; L3 350,893; L4 682,834; L5 1,012,500; L6 1,470,000; L7 1,896,250 | https://www.levels.fyi/companies/openai/salaries/software-engineer/locations/greater-london-england-united-kingdom |
| Anthropic | USD 870,000 | SWE 482,500; Senior 621,136; Lead 857,750; Staff 1,295,000 | https://www.levels.fyi/companies/anthropic/salaries/software-engineer/locations/greater-london-england-united-kingdom |

Flags: these are the most survivor-biased numbers in this report. They include private-company equity valued at recent round prices (illiquid, can be marked down, and OpenAI and Anthropic valuations have moved by multiples). Samples are very small in London. The Anthropic job-ad base (GBP 325k to 485k staff) sits well below the Levels.fyi Staff TC of USD 1.295m, consistent with most TC being equity. Do not plan around equity value as cash.

### 4c. Not obtained
- Google DeepMind London: Levels.fyi page path 404 under the slugs I tried; no job ad pay data found. Not found.
- Nscale (neocloud): careers page opened (https://www.nscale.com/careers) but no pay or job list; job-board APIs I tried returned not found. Not found.

## 5. Trading firms, HFT, hedge funds (London, systems/infra relevant)

Direct infrastructure/platform pay data for these firms is scarce. What I have:

### 5a. Levels.fyi London Software Engineer TC (USD, checked, n not shown, self-reported)

| Firm | Headline median TC | Details | URL |
|---|---|---|---|
| Hudson River Trading | USD 500,000 | L1 410,084; L2 487,685; L3 (senior) 492,500 | https://www.levels.fyi/companies/hudson-river-trading/salaries/software-engineer/locations/greater-london-england-united-kingdom |
| Jump Trading | USD 450,000 | Base 250,000 plus bonus 200,000 (median components) | https://www.levels.fyi/companies/jump-trading/salaries/software-engineer/locations/greater-london-england-united-kingdom |
| Jane Street | USD 300,000 | L1 367,433; L2 343,300; L3 449,763; L4 378,375 (non-monotonic, tiny samples, headline median below every level, so it mixes titles or rows) | https://www.levels.fyi/companies/jane-street/salaries/software-engineer/locations/greater-london-england-united-kingdom |
| Optiver | USD 406,250 | L3 373,125; L4 482,778; L5 446,500 | https://www.levels.fyi/companies/optiver/salaries/software-engineer/locations/greater-london-england-united-kingdom |
| Citadel | USD 420,000 (headline) | One level "Software Engineer" 527,639 (5 to 6 yrs exp); base 260,000, stock 160,000 per Levels.fyi pay mix. Headline 420k vs level 528k inconsistency signals a tiny sample | https://www.levels.fyi/companies/citadel/salaries/software-engineer/locations/greater-london-england-united-kingdom |
| Millennium | USD 287,500 | SWE 236,400; Senior 306,667; Lead 500,000; Principal 665,000 | https://www.levels.fyi/companies/millennium/salaries/software-engineer/locations/greater-london-england-united-kingdom |
| Man Group | USD 181,199 | Base 121,681 plus bonus 59,518 | https://www.levels.fyi/companies/man-group/salaries/software-engineer/locations/greater-london-england-united-kingdom |

Important: these are software engineer (largely developer) titles. Infra, Linux, network and production roles at these firms often pay below dev-track and below quant-dev, but I found no verified London numbers for infra tracks.

### 5b. Official ads
- Jane Street London roles exist for Linux Engineer, Production Engineer, Senior Network Engineer, IT Infrastructure Security Engineer, Data Centre Engineer, Cybersecurity Engineer and IT Operations Engineer (opened via the public job-board API). None of the ads I read (Linux, Production, Cybersecurity) contained a salary range. Status: pay not found. Example ad ID list: https://www.janestreet.com/join-jane-street/apply/8651286002
- IMC: only a London ML Engineer ad found, no infra ads checked. Not found.
- HRT careers page opened (https://www.hudsonrivertrading.com/careers/?location=London), no listings rendered and no pay shown. Not found.
- XTX, Optiver, Citadel, Millennium, Jump, Man ads: no pay data obtained.

Reading: HFT and prop shop London pay for software engineers is about USD 400k to 500k TC at mid to senior per this self-reported data, which is similar to Google L5 to L6 level. For infra roles the number is uncertain.

## 6. Sources I could not open or that were gated

- Hays UK Workforce Trends and Salary Guide 2027: landing page opened (https://www.hays.co.uk/salary-guide), says it is built from 11,200 employers and professionals, but the salary tables are behind a form. No figures captured.
- Robert Walters salary survey: URL tried returned 404. Not found.
- Selby Jennings guide, IT Contracting rate pages, Companies House filings: not opened in this session. Not done.
- Levels.fyi pages return the .md summary, which omits per-level sample counts and individual offers. Full pages might show n.
- Web search was rate limited during the session, so I relied on direct fetches of known URLs.

## 7. Bias and quality flags (summary)

- Survivor bias: Levels.fyi over-represents high offers at famous employers. Banks and insurers are under-represented or garbled (Barclays levels are non-monotonic).
- Self-reporting bias: figures are unverified from my side even though Levels.fyi claims offer-letter checks.
- USD mixing: all Levels.fyi values are USD, whereas ITJobsWatch and job ads are GBP. The Anthropic Platform Connectivity ad is in USD. Do not add them directly.
- Tiny samples: Cloud Security perm n=6, Principal DevOps perm n=7, Cloud Security contract n=12, SRE contract n=28, SRE perm n=35, many Levels.fyi levels.
- Advertised vs achieved: ITJobsWatch is asking pay in ads. Achieved pay at the top end is higher than advertised because top roles are rarely advertised with salaries.
- Base vs total: AI lab ads give base only; trading firm and big tech figures are total. Compare like with like.
- Title mismatch: Levels.fyi pages are SWE title, not infra/SRE/platform.

## 8. What this means for an enterprise AWS Cloud Foundation engineer (my synthesis, not sourced)

1. The enterprise market tops out around GBP 100k to 115k base for individual-contributor platform roles (P90 of ads), with architects at about GBP 100k median.
2. Contracting at median GBP 550 per day is not a clear win over permanent after IR35 and downtime.
3. The jump to GBP 200k to 500k+ requires moving to big tech, AI labs or trading firms, where the bar is distributed systems, Kubernetes at scale, GPU or low-latency infrastructure and software engineering depth, not cloud foundation governance alone.
4. Cloud foundation, SCP and landing zone work maps most naturally to cloud security and security platform roles at AI labs (Anthropic Staff Software Security Engineer London GBP 255k to 325k base) and to big tech cloud security teams, but those are staff-level asks.
