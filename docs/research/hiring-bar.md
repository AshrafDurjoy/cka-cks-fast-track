# Hiring bar for UK infrastructure, platform, SRE and systems roles

Research date: 2026-12-01. Audience: an engineer with enterprise AWS Cloud Foundation experience (landing zones, Control Tower, SCPs, Terraform, networking, CI/CD, guardrails, cost) and Python scripting, no heavy software-engineering background.

## How to read this document

- **checked** = I opened the page with a fetch and read the text I cite.
- **snippet only** = I saw the claim only in a search-result excerpt and did not open the page, or the page failed to load.
- **partial** = page opened but the fetch was truncated, so only the part I read is cited.
- Evidence quality warning: official hiring pages for these employers rarely describe infrastructure interview loops. Most of the loop detail below comes from interview-coaching and aggregator sites (Prepfully, IGotAnOffer, interviewing.io, techinterview.org). Those are commercial and secondary. I did not find first-person blog or Blind write-ups from ops/cloud people who got into these firms. Treat loop detail as plausible, not verified.
- Several sources failed to open (HTTP 403 or 429): Meta Careers, Anthropic's candidate guidance, TrueInterview (Anthropic, Optiver), Final Round AI, Dataford (G-Research), OpenAI careers. Claims that rest on them are marked snippet only.

## Executive summary

1. Roles split into three bands by coding bar:
   - **Practical-coding band** (scripting and tooling, plus deep Linux or networking, plus troubleshooting): Google SRE systems-engineering track, Meta production engineer, Jane Street Linux Engineer, trading-firm Linux and systems engineer roles, Nscale SRE and operations roles.
   - **Software-engineer band** (LeetCode medium or harder, production code, multi-part build problems, distributed system design): Anthropic and OpenAI infrastructure engineer roles, Amazon SDE, Google SRE software-engineering track, quant firm software roles.
   - **Competitive-programming band**: HRT, Optiver software tracks, Jump, Citadel Securities engineering. Not realistic from a scripting start inside 12 months.
2. Your cloud foundation background is a genuine asset for Anthropic cluster and cloud infrastructure postings and for Nscale, but those postings still ask for a systems language and software-engineer depth at the senior levels.
3. The biggest skill gap in every band is the same: Linux internals and networking depth (not cloud console or Terraform depth), plus coding fluency under live conditions.

## 1. London trading firms and hedge funds

### Jane Street (best-documented)

| Claim | Status | Source |
|---|---|---|
| Jane Street has a separate London "Linux Engineer" role in IT and Systems Engineering. | checked | https://www.janestreet.com/join-jane-street/position/8651286002/ |
| Posting says "We don't expect you to come in with deep experience; we're happy to hire smart problem-solvers", but the job "leans much more toward engineering than a traditional operations role: relentless automation instead of manual toil", and "You'll build systems, not just operate them." | checked | same |
| Requirements: OS fundamentals, computer architecture, systems programming concepts (sockets, virtual memory, process life cycle), basic network protocols, command-line fluency and troubleshooting, "someone who solves problems by writing code (in any language)". | checked | same |
| Posting describes Linux Engineering and Software Engineering as "two ends of a spectrum" and says Jane Street will advise candidates which fits. | checked | same |
| Jane Street's own SWE prep page: Zoom technical interview, then in-person final rounds "mostly, if not exclusively, focused on collaborating on a series of coding problems"; real language not pseudocode; no PhD or masters needed; avoids "algorithm bingo". | checked | https://www.janestreet.com/preparing-for-a-software-engineering-interview/ |
| Jane Street says it may suggest another position depending on background and is upfront about which roles you are considered for. | checked | same |
| Third-party SWE loop: recruiter call (30 min), technical phone screen (1 hour, one LeetCode-medium style question in two parts), onsite 3 coding and design hybrid rounds (75 min each, CoderPad) plus a 75-minute project deep dive; about 4 weeks end to end. | checked (secondary, SWE only, not the Linux role) | https://interviewing.io/jane-street-interview-questions |
| A third-party site lists older Linux Engineer requirements including deep Unix internals, C, and tools such as gdb, perf, eBPF. | snippet only | https://www.tradermath.org/firms/jane-street/jobs/linux-engineer-in-london-f68cdb |

I found no checked source for the Linux Engineer interview stages. Assume it is a variant of the above: a coding screen plus a Linux and systems conversation. This is an inference.

### HRT (Hudson River Trading)

- techinterview.org describes the SWE loop: 45-minute online assessment at competitive-programming level (stated pass rate roughly 30%), 60-minute phone screen, then 4 to 6 onsite rounds with 2 to 3 hard coding rounds, a low-latency systems round (kernel bypass, lock-free structures, cache and NUMA), a probability round, and C++ dominant. Status: checked (secondary aggregator, unverified claims, SWE track).
- Glassdoor London page (snippet only): lists "Linux Engineer" as the quickest process (average 1 day) and "Trading Operations" as the slowest (120 days). Tiny samples; do not rely on it. Status: snippet only. https://www.glassdoor.co.uk/Interview/Hudson-River-Trading-London-Interview-Questions-EI_IE470937.0,20_IL.21,27_IC2671300.htm
- Implication: HRT software tracks are out of reach. A Linux or systems role, if open in London, is a separate and lower coding bar, but I have no checked loop for it.

### G-Research

- Dataford "Systems Engineer" guide (snippet only): emphasises Linux administration, file systems, Bash, Linux networking including multicast, the kernel, the boot process, and low-level reasoning. Page failed to open (429). https://dataford.io/interview-guides/g-research/systems-engineer
- Glassdoor (snippet only) shows a mix of one-on-one, skills test and phone interviews; no useful detail.
- This is the best fit I found for an ops-heavy profile at a London quant firm, but it is unverified.

### Optiver, IMC, Jump, Citadel, Millennium, Man Group

- Optiver (snippet only, TrueInterview): all tracks share an online assessment, recruiter call, one to three technical phone rounds, then a final; software engineers get object-oriented simulations with hidden tests, a fundamentals quiz and infrastructure design; speed is graded at every stage. Page failed to open. https://trueinterview.io/study/optiver-interview-process
- IMC (snippet only, Variance directory): assessment for some roles then interviews; content varies by stream. https://www.thequantprepapp.com/guides/quant-firm-interview-processes
- Jump, Citadel, Millennium, Man Group: I found no usable source. Not covered. Do not infer.

## 2. AI labs and neoclouds in London

### Anthropic

| Claim | Status | Source |
|---|---|---|
| Staff Infrastructure Engineer, Cluster Infrastructure (London): minimum qualifications include deep distributed systems, reliability and cloud platform expertise, "strong proficiency in at least one systems language (e.g., Rust, Go, or Python)", Terraform proficiency, track record of multi-quarter cross-team initiatives. Preferred: 10+ years software engineering, hyperscale operations, Kubernetes internals, cloud networking (VPC, Transit Gateway, Direct Connect, BGP), CNI and eBPF. Salary range GBP 325,000 to 485,000. | checked | https://job-boards.greenhouse.io/anthropic/jobs/5211297008-79 |
| Education line: "Bachelor's degree or an equivalent combination of education, training, and/or experience". | checked | same |
| Typical loop: recruiter screen, a 60 to 90 minute coding assessment (CodeSignal or similar), hiring manager call, virtual onsite (coding, system design, project deep dive, values interview), references and team matching. | snippet only (page returned 403) | https://www.finalroundai.com/blog/anthropic-interview-process |
| Infrastructure loop: online assessment about 90 minutes, one problem in four escalating levels, standard library only; onsite 4 to 7 rounds; stages two to three weeks apart so one to three months total; prompts include distributing a hundreds-of-GB model to 100 to 1,000 GPU workers. | snippet only (page returned 429) | https://trueinterview.io/study/anthropic-infrastructure-engineer-interview-process |

Reading: a Terraform and AWS landing zone background matches the preferred cloud-networking and IaC bullets, but the posting is a Staff-level software-engineering role. Mid-level equivalents will still be tested on production-quality code. This employer is a software-engineer-level target.

### OpenAI

- London "Software Engineer, Cloud Infrastructure": titled as a software engineering role, "at least five years of experience building core infrastructure", "strong software engineering skills", Kubernetes cluster lifecycle, Terraform named as relevant. Status: snippet only (page failed to open). https://openai.com/careers/software-engineer-cloud-infrastructure-london-uk/
- London "Software Engineer, ChatGPT Infrastructure": 4+ years professional software engineering, backend or distributed systems. Status: snippet only. https://openai.com/careers/software-engineer-chatgpt-infrastructure-london-uk/
- Interview loop: no source found.

### Google DeepMind

- No DeepMind-specific source found. DeepMind and Google Large Models SRE roles appear under Google SRE postings (see section 3). Status: snippet only. Treat as Google SRE bar.

### Nscale

- Nscale's Greenhouse board listed 214 jobs including many network, systems and data-centre operations roles; the fetch of the specific SRE posting redirected to the job list. Status: checked for the job list, https://job-boards.greenhouse.io/nscaleoperationsukltd
- Site Reliability Engineer posting (snippet only): 2 to 5 years in SRE, systems or software engineering "in Data Center Environment"; 2+ years programming (Python, Go or similar) "with interest in automation and tooling"; working Linux, networking and distributed systems knowledge; cloud, Kubernetes, GPU, HPC and InfiniBand or RDMA are preferred, not required. https://job-boards.greenhouse.io/nscaleoperationsukltd/jobs/4879885101
- Centre of Excellence Senior Engineer posting (snippet only): 5+ years technical infrastructure, data centre or operations, hardware-oriented. https://job-boards.eu.greenhouse.io/nscaleoperationsukltd/jobs/4996351101
- No interview-loop source found. Reading from the postings: this is the most ops-tolerant employer in the AI group, with a Python scripting level coding expectation. Pay is likely below the quant and AI lab levels (estimate; I did not find a salary).

## 3. Big tech London

### Google SRE

Source: Prepfully Google SRE guide, written with Google SRE staff and candidates, updated 23 Nov 2026 (checked, mostly read, final section truncated): https://prepfully.com/interview-guides/google-site-reliability-engineer

- Two tracks: Systems Engineering (SRE-SE) and Software Engineering (SRE-SWE). The recruiter picks based on past work and "may put you on the SRE-SWE track if your strongest work is in DSA".
- Stages: recruiter screen (30 min); 45-minute technical phone screen in a shared Google Doc, no compiler, often scripting plus Linux internals; a second phone screen in some loops; onsite of 4 to 5 interviews of 45 to 60 minutes: practical coding and scripting, deep Linux internals or networking (you choose), troubleshooting, non-abstract large system design (NALSD), and Googleyness; then hiring committee and team match.
- Coding for SRE-SE is practical: tail on a file too big for memory, ping a list of hosts and find slow ones, find the most frequent IP in a log, a bash and cron schedule. Follow-ups probe empty input, data that does not fit in memory, parse failures.
- Linux or networking round runs until the interviewer "hits bedrock": inodes, signals, process states, load, TCP states and TIME_WAIT, DNS, packet-capture reasoning.
- Troubleshooting round is a verbal incident simulation scored on scoping, hypotheses, elimination, locating and fixing.
- NALSD requires sizing (number of machines, failure behaviour), done in a basic then scaled design. This is the hardest round for people without distributed-systems experience.
- Google states it asks "every SRE candidate to code something, whatever their background".

Other Google SRE sources:
- IGotAnOffer Google SRE guide: opened but only the intro was read. It says the process needs "strong coding skills for LeetCode-style problems". Status: partial. https://igotanoffer.com/blogs/tech/google-site-reliability-engineer-interview
- IGotAnOffer snippet on requirements: mid to senior roles typically 5 to 7 years writing code and 3+ years troubleshooting distributed systems. Status: snippet only.
- Google London SRE postings (snippet only, third-party job boards): ML Infrastructure Large Models SRE asks 5 years software development in a programming language, 3 years distributed systems, "Bachelor's degree in Computer Science or a related technical field or equivalent practical experience". Staff SRE, Google Distributed Cloud: 8 years software development, Kubernetes, Linux and networking internals. https://www.byp.network/jobs/431749884-site-reliability-engineer-ml-infrastructure-large-models-sre-at-google and https://www.eurotoptech.com/jobs/preview/staff-software-engineer-site-reliability-engineering-google-distributed-cloud-google-london-2518857
- Google's own careers interview-tips page returned no content when fetched. Status: not usable.

Note the tension: the Prepfully guide shows a practical, ops-friendly SRE-SE loop, but live London postings I saw ask for 5 or more years of software development. Whether a cloud-ops background clears the resume screen for those postings is unverified.

### Meta production engineer

Source: IGotAnOffer Meta PE guide, updated 21 Jan 2026 (checked, partial): https://igotanoffer.com/blogs/tech/facebook-production-engineer-interview

- Stages: resume screen (described as the most competitive step), recruiter screen (15 to 30 min), optional 20-minute online assessment of 18 multiple-choice questions on Linux commands, OS concepts and networking, then two 45-minute technical screens (one coding, one Linux and systems), then an onsite of 4 to 5 interviews (coding with two problems, Linux systems, networking where applicable, design and architecture, career). 2 to 8 weeks total. The guide describes the coding screen as algorithm questions in an editor without autocomplete.
- Example coding questions listed are easy to medium level and often file or data processing (parse CSV, count emails in a file, find the faulty commit by bisection), with some trie and graph-cycle items.
- Linux examples: what happens on `ls -l`, memory allocation with 1TB demand on 16GB, high CPU with low disk I/O.
- Compensation figures quoted in that guide are US figures; I did not verify London pay.
- Meta Careers official page failed to load (429).
- Separate Calibrd write-up (snippet only) says the London loop for generic software roles has two coding rounds plus design and behavioural, with team matching before offer. https://www.calibrd.com/interview-prep/meta-london-interview
- Meta PE is the most documented "software plus systems" hybrid. Both coding and Linux are examined, so neither can be weak.

### Amazon

- Amazon's official interview loop page opened but its body content was empty in the fetch. Status: checked, no usable content. https://atoz.amazon/en-us/jobs/hiring-process/interview-loop
- Prepare.sh summary (checked, partial): Amazon states about three to six weeks end to end; online assessment for many SDE roles; loops of 2 to 7 interviews; Leadership Principles in nearly every round; a Bar Raiser. https://prepare.sh/articles/amazon-interview-process-2026
- Roles such as Systems Development Engineer, Cloud Support Engineer, and ProServe cloud roles probably have a different, lower coding bar than SDE. I searched for these but found no checked source. This is an inference, not a finding.
- AWS-specific reading: your enterprise landing zone experience maps well to Professional Services or Solutions Architect style roles. Those were not in scope of the sources I found, so I make no claim on their bar.

## 4. How people without a CS background got in

I found no first-person write-ups (blog or Blind) of cloud or sysadmin people entering any of these employers. What I did find:

- Jane Street (checked): the Linux Engineer posting accepts command-line fluency learned from "side projects, or time spent administering a campus computer lab", and says it hires smart problem-solvers and teaches the rest. The SWE page says no PhD or masters needed. This is official evidence that a CS degree is not required, but the interview still demands coding.
- Google (checked via Prepfully): treats troubleshooting as "a transferable skill from any domain" regardless of how you learned it. Coding is still required for everyone.
- Anthropic (checked): degree requirement allows equivalent experience.
- Google postings (snippet only): "or equivalent practical experience".
- Gap: no evidence on how often these entry paths convert for people with only scripting-level code.

## 5. Which roles accept ops-heavy profiles

Ordered from most to least ops-tolerant (my judgement from the sources above):

1. Nscale data-centre, network and SRE roles (snippet only).
2. Trading-firm Linux, systems, network and IT infrastructure engineer roles, e.g. Jane Street Linux Engineer (checked), G-Research Systems Engineer (snippet only).
3. Google SRE-SE track (checked, via secondary guide).
4. Meta production engineer (checked, via secondary guide).
5. Amazon operations-adjacent roles (unverified).
6. Anthropic and OpenAI infrastructure engineers (checked posting for Anthropic; snippet only for OpenAI). Software engineer level.
7. HRT, Optiver, Jump software tracks and Amazon SDE. Software engineer or competitive-programming level.

Note that "Linux Engineer" at Jane Street is explicitly not a traditional operations job: the posting says automation and in-house tooling are central.

## 6. Preparation hours (ESTIMATE, not sourced)

These are my own estimates for someone starting from Python scripting, solid Terraform and AWS, and working Linux and network knowledge from enterprise cloud work. They assume focused practice, not passive reading, and assume you write and run code daily. Individual variance is large.

| Target | Estimated hours | Notes |
|---|---|---|
| Practical SRE coding bar (Google SRE-SE, Nscale, trading-firm Linux roles): log parsing, file and stream handling, Bash, edge cases, complexity talk, in a plain editor | 120 to 200 | Mostly fluency, not new theory |
| LeetCode-easy-to-medium reliably within about 20 minutes per problem (Meta PE, Amazon screens, Jane Street phone screen) | 250 to 400 | About 150 to 250 solved problems, plus timed mock interviews |
| Linux internals and networking depth to Google or Jane Street level (inodes, signals, virtual memory, TCP states, DNS, packet captures, perf, strace, eBPF basics) | 100 to 200 | Partly overlaps with your existing knowledge; cloud console skills do not count |
| NALSD or distributed-systems design with capacity maths | 60 to 120 | Needs deliberate practice with sizing, not diagrams |
| Production-quality coding for Anthropic or OpenAI infra loops (multi-part build problems, Go or Python, tests) | 400 to 700 total | Includes building two or three real tools in Go or Python |
| HRT, Optiver, Jump software tracks (competitive programming, C++) | 1,500 or more | Not realistic in 12 months |

Realistic 12-month budget at about 10 to 12 hours per week is about 520 to 620 hours. That covers the practical band with margin and the software-engineer band only tightly.

## 7. Verdict: reachable within 12 months from an ops/cloud background

| Employer group | Realistic in 12 months? | Confidence | Minimum skill gap to close |
|---|---|---|---|
| Nscale and similar neocloud ops, SRE, network and systems roles | Yes, the most reachable | Medium (job postings only, no loop evidence) | Python or Go at working level, Linux and networking troubleshooting, data-centre and Kubernetes familiarity; GPU and InfiniBand knowledge is preferred. Pay is likely the lowest of the groups. |
| Trading-firm Linux, systems or infrastructure engineer roles (Jane Street Linux Engineer, G-Research Systems Engineer, similar) | Plausible but selective: realistic for one or two applications, not a safe bet | Low to medium (Jane Street posting checked; loop and other firms unverified) | Linux internals, C-level systems concepts (sockets, virtual memory, process lifecycle), practical coding screen, evidence of automation work. Competitive-programming roles at HRT, Optiver and Jump excluded. |
| Big tech: Google SRE-SE and Meta production engineer | Plausible with 300 to 600 focused hours; competitive and the highest-risk resume screen | Medium for the loop shape, low for hit rate | LeetCode easy-to-medium at speed, practical scripting, deep Linux or networking, NALSD. Google London postings seen asked for 5+ years of software development, so resume-screen risk is real. |
| Amazon cloud or ops-adjacent roles | Likely reachable but pay is lower than other groups | Low (no checked loop) | Leadership Principles stories, AWS depth; the coding bar depends on role. |
| Anthropic, OpenAI, DeepMind infrastructure engineer | Not reliably in 12 months; stretch only | Medium (Anthropic posting checked; OpenAI snippet only) | Production-grade coding in Go, Python or Rust, distributed systems design, Kubernetes internals, evidence of owned systems. Realistically an 18 to 36 month path via an intermediate SRE or platform role. |

## 8. Suggested next verification steps

- Find first-person write-ups for Jane Street Linux Engineer and Google SRE-SE from ops or sysadmin backgrounds (Blind, Reddit r/sre, r/sysadmin, personal blogs). I did not find any.
- Ask a recruiter (Jane Street, Google, Meta) directly which track and coding level applies to a cloud foundation profile. Jane Street's posting invites this.
- Re-open sources that failed (Meta Careers, Anthropic candidate guidance, OpenAI careers, Dataford, TrueInterview) before relying on any snippet-only claim above.
- Not covered at all: Citadel, Millennium, Man Group, IMC, Jump, DeepMind London infrastructure roles, UK salary data. Search for these before drawing conclusions.
