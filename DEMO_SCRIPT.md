# Claude Code — FinTechCo Executive Demo Script
### 40-Minute Meeting | CTO + Head of Digital Transformation

---

## Participants & Dynamics

| Role | Name | Mindset | What they need to hear |
|------|------|---------|------------------------|
| CTO | — | 20+ yrs FS, security-first, skeptical of hype, owns delivery risk | "This is auditable, controllable, and won't break prod" |
| Head of Digital | — | AI advocate, forward-thinking, owns transformation mandate | "This moves fast and compounds value over time" |
| You (AE/SE) | — | Trusted technical advisor | Bridge both worlds — concrete evidence, no fluff |

**Ground rule:** The CTO will push back. That's good. Pushback means engagement.

---

## Agenda Overview

| Segment | Duration | Focus |
|---------|----------|-------|
| 0:00 – 0:05 | 5 min | Opening + discovery |
| 0:05 – 0:15 | 10 min | Slide 1–4: UVP, differentiators, team ROI |
| 0:15 – 0:35 | 20 min | Live technical demo |
| 0:35 – 0:40 | 5 min | Evaluation plan + next steps |

---

## SEGMENT 1 — Opening & Discovery (5 min)

**Goal:** Understand their current state, establish credibility, set the agenda.

**Open with:**
> "Before I show you anything — I want to understand where you sit today. When a developer on your team needs to build something net-new, what does that actually look like from idea to first PR?"

*Listen. Take notes. You're looking for:*
- Where time is lost (meetings, boilerplate, reviews)
- Where risk lives (compliance, manual testing, deployments)
- What "good" looks like to them

**Follow-up if CTO is quiet:**
> "What's your biggest concern when a junior dev is working on something in your core banking stack?"

**Expected CTO response:** Something about code quality, security, or untested paths.

**Transition:**
> "That's exactly the tension we want to show you how to navigate. The demo I've built lives in that exact space — data ingestion, analysis, risk scoring, a production web service. We built it in Claude Code. I'll show you the output, then we'll go under the hood."

---

## SEGMENT 2 — Slides (10 min)

*Keep slides tight. These are conversation anchors, not a lecture.*

---

### SLIDE 1 — What Claude Code Actually Is (2 min)

**Title:** "Claude Code is your senior engineer — inside the terminal."

**Key points to land:**
- Not a chat window. Not autocomplete. A **full autonomous coding agent** that reads your entire repo, plans, writes, tests, and iterates.
- Lives in the developer's terminal or IDE — no new tool, no context switching.
- Works in any language, any framework. It reads your codebase first.

**Say:**
> "The mental model shift is this: you stop typing code and start reviewing it. Your developers describe what they need. Claude Code figures out how to do it — reads the relevant files, writes the implementation, runs the tests. If a test fails, it fixes it."

**CTO will likely ask:** "So it just generates code and hopes for the best?"

**Handle it:**
> "No — and that's the key distinction. It doesn't generate blindly. It reads your existing code, understands your patterns, and works within them. If your team uses a specific error handling style or naming convention, it picks that up. And it never pushes — a human approves every action. You can set it to ask permission before any file write, any shell command."

---

### SLIDE 2 — Why Claude Code, Not GitHub Copilot (2 min)

**Title:** "Copilot autocompletes. Claude Code builds."

| | GitHub Copilot | Claude Code |
|---|---|---|
| Scope | Single file, line completion | Entire repo, multi-file changes |
| Autonomy | Suggestion only | Plans + executes + tests |
| Context | Current file | Full codebase + history |
| Testing | None | Writes and runs tests |
| Review | N/A | Diffs every change for human approval |
| Security | None | Blocks destructive commands by default |

**Say:**
> "Copilot is a better autocomplete. Claude Code is a better engineer. For FinTechCo, that means the 120 SWEs you have aren't 10% faster — they're able to take on work they couldn't have taken on before."

---

### SLIDE 3 — What This Means for Your Teams (3 min)

**Title:** "ROI isn't one number — it's three conversations."

**For the CTO — Engineering Quality:**
- Claude Code writes tests alongside code. Every function. No exceptions unless you override.
- It reads your security patterns and follows them. SQL? It uses parameterised queries. API keys? It checks your `.env` convention and follows it.
- Code reviews become higher-signal: reviewers focus on architecture, not boilerplate.
- Estimated: **40–60% reduction in time-to-first-PR** for well-scoped tasks.

**For the Head of Digital — Speed of Innovation:**
- Prototypes in hours, not sprints. Business stakeholder describes a requirement; a working endpoint exists same day.
- Data science work (EDA, visualisation, model scaffolding) — tasks that took 3 days take 3 hours.
- AI features (like the chat interface I'll show you) go from "6-week effort" to "afternoon with review."
- Estimated: **2–3x throughput increase** on greenfield feature work.

**For FinTechCo specifically:**
- 120 SWEs × 1 saved hour/day = 600 engineer-hours/week recovered
- 40 Data Scientists × faster EDA = more models shipped, faster insights
- 20 SREs × Claude Code reading runbooks + code = faster incident diagnosis

**Say to Head of Digital:**
> "The transformation mandate you have — this is the enabler, not just the accelerant. You're not just moving faster. You're changing what's possible."

---

### SLIDE 4 — Security & Control Model (3 min)

*This is the CTO's slide. Give it time.*

**Title:** "You are always in control."

**Key controls:**
1. **Permission mode** — Claude Code asks before every file write, shell command, or network call. Fully configurable.
2. **No code leaves your machine** — runs locally. Your IP, your data, your environment.
3. **Audit trail** — every action is logged. You can replay exactly what Claude Code did to produce any commit.
4. **Model isolation** — your code is not used to train models. Enterprise agreement available.
5. **CLAUDE.md** — you write the rules. Secrets via env vars only. Naming conventions. Test requirements. It follows your playbook, not ours.

**For FinTechCo's APRA/compliance context:**
> "Every action Claude Code takes is human-approved before it hits your repo. Your CI/CD pipeline, your peer review process, your compliance gates — none of that changes. Claude Code lives upstream of all of it."

**Likely CTO pushback:** "What stops it from doing something destructive?"

**Handle it:**
> "By default it will ask permission before any destructive action — deleting files, running migrations, pushing code. We also set it to never skip hooks, never bypass signing. In our demo project, you'll see it doesn't touch the `.env` file or commit secrets — that's CLAUDE.md in action."

---

## SEGMENT 3 — Live Technical Demo (20 min)

*This is the centrepiece. Keep the terminal visible. Talk through every step.*

---

### DEMO SETUP (before the meeting)

```bash
# Terminal should have these ready:
cd /Users/akshay.koul/Documents/FinTechCo/claude-fintechco-demo
source .env
# Dashboard running at http://127.0.0.1:5000
python3 src/api.py &
```

Browser tabs pre-open:
1. `http://127.0.0.1:5000` — dashboard
2. GitHub repo: `https://github.com/akshaykoul/claude-fintechco-demo`

---

### DEMO BEAT 1 — "This project started with a sentence" (3 min)

**Show:** GitHub repo commit history

**Say:**
> "This entire project — data pipeline, risk engine, six analysis modules, fifteen API endpoints, a full dashboard UI, an AI chat interface, and 54 passing tests — was built using Claude Code. Every file you see here was written by Claude Code with human review."

**Show:** `git log --oneline` in terminal

> "The first commit was a blank folder and a sentence: 'Build a FinTech risk dashboard that fetches US economic data, runs risk analysis, and serves it as a web API.' That's it. Let me show you what came out."

**Open dashboard in browser.**

---

### DEMO BEAT 2 — Walk the dashboard (4 min)

**Say:**
> "What you're looking at is a live economic risk dashboard. It's pulling 36 months of US unemployment data from the Federal Reserve, running our proprietary risk scoring model, and rendering everything in real time."

**Walk each panel:**

1. **Hero stats row:** Latest rate, YoY change, 3-month momentum, composite risk score
   > "That composite score isn't a lookup table. It's a 3-factor model — rate level, trend direction, and 12-month volatility — combined into a single 0-100 signal."

2. **Trend chart (scroll it):**
   > "The trend chart is scrollable across the full 36-month window. That's a product decision Claude Code made — it noticed the data density and chose a scrollable canvas. We kept it."

3. **Phillips curve scatter:**
   > "The Phillips Curve is a live regression. Claude Code wrote the OLS calculation as a backend endpoint — it didn't do the maths in JavaScript. That means it's testable, consistent, and reusable."

4. **Risk history table:**
   > "Every month classified as LOW, MEDIUM, or HIGH. Sortable. Distribution bar shows the breakdown at a glance."

5. **Chat interface:**
   > "This is where it gets interesting."

---

### DEMO BEAT 3 — Live AI chat (3 min)

**Type into the chat box (live):**

First message:
> "What's the current unemployment risk and what's driving it?"

*Wait for response. It will cite the actual data: current rate, trend direction, composite score.*

**Say:**
> "Notice it's not hallucinating. It has the live data snapshot in its context — current rate, YoY change, momentum, volatility. It's an analyst assistant that knows your data."

Second message:
> "How does the Phillips Curve look and what does it mean for interest rate decisions?"

*Wait for response. It will cite the correlation and offer the economic interpretation.*

**Say:**
> "This chat interface — including the system prompt that grounds it in real data — was written by Claude Code in one session. It's powered by Claude Haiku, our fastest model. The latency you're seeing is the API round trip, not processing time."

---

### DEMO BEAT 4 — Under the hood: CLAUDE.md (3 min)

**Open `CLAUDE.md` in the terminal or VS Code.**

**Say:**
> "This is the operating manual Claude Code follows. Every session, it reads this first. Let me show you what's in it."

**Highlight:**
```
## Coding Rules
- Secrets via environment variables only — never hardcoded in source
- Small, readable functions; comments only where logic isn't obvious
- No unnecessary dependencies
```

> "These aren't suggestions. If I ask Claude Code to hardcode a key, it refuses and explains why. It follows your team's conventions the way a well-onboarded engineer would."

**Show `.env.example` and `.gitignore`:**
> "No keys in the repo. The `.env` is gitignored. This is the security model working — Claude Code set it up this way because CLAUDE.md said secrets via env vars only."

---

### DEMO BEAT 5 — Live build: adding a new feature (7 min)

*This is the most powerful beat. Show Claude Code working in real time.*

**Setup — open Claude Code in terminal:**
```bash
claude
```

**Type the following prompt (read it aloud as you type):**
> "Add a `/forecast` endpoint to `src/api.py` that returns a simple linear extrapolation of the unemployment rate for the next 3 months, based on the last 6 data points. Return JSON with `month`, `forecast`, and `confidence` (high/medium/low based on the R² of the trend fit). Add a test for this endpoint in `tests/test_api.py`."

**Let it run. Narrate as it works:**

> "Watch what it's doing — it's reading `api.py`, reading `risk.py`, reading the test file. It's not starting from scratch. It's working in the context of the existing codebase."

*When it finishes:*
> "Let's run the tests."

```bash
pytest tests/test_api.py -v -k forecast
```

> "New endpoint. New test. Passing. That took [X minutes]. In a normal sprint, that's a story, a PR, a review cycle — probably two days. We just did it in the meeting."

**Open the endpoint in the browser:**
```
http://127.0.0.1:5000/forecast
```

> "That's now live. The dashboard could consume this with three lines of JavaScript."

---

## SEGMENT 4 — Evaluation Plan & Next Steps (5 min)

---

### The Ask

**Say:**
> "We're not asking you to commit to a rollout. We're asking for a structured 30-day evaluation with three teams. Here's what that looks like."

---

### Evaluation Plan — 30 Days

**Week 1 — Onboarding (no cost):**
- 2-hour technical deep-dive with your principal engineers
- Set up Claude Code on 5 developer machines
- Configure CLAUDE.md for your stack (Java/Python/TypeScript, your naming conventions, your test requirements)

**Weeks 2–3 — Controlled pilots:**
- **Team A (2 SWEs):** Greenfield microservice. Measure: time-to-PR, test coverage, review cycles.
- **Team B (2 data scientists):** EDA + model scaffolding on existing dataset. Measure: hours saved, output quality.
- **Team C (1 SRE):** Incident runbook automation. Measure: diagnosis time, documentation quality.

**Week 4 — Review:**
- Data readout: velocity, quality, developer NPS
- Security review: audit logs, permission model walkthrough
- Commercial discussion based on team sizing

---

### Success Metrics (agree on these now)

| Metric | Baseline | Target |
|--------|----------|--------|
| Time from ticket to first PR | Measure week 1 | 40% reduction |
| Test coverage on new code | Measure week 1 | ≥80% on Claude Code output |
| Developer satisfaction (1–10) | — | ≥7 |
| Security incidents from AI code | 0 | 0 |

**Say:**
> "We'd rather have you measure us than take our word for it. These are the metrics we're willing to be held to."

---

### Handle the CTO's final objection

**Most likely:** "What's the risk if your model does something we didn't expect?"

**Answer:**
> "The risk is the same as a new senior engineer making a decision you didn't anticipate — which is why the review process doesn't change. Every commit still goes through your pipeline. Claude Code doesn't bypass any of your existing controls. The difference is you have a full audit trail of every decision it made, which is more than you get from most engineers."

---

### Close

**To CTO:**
> "What would you need to see in the security model to feel comfortable running a pilot?"

**To Head of Digital:**
> "What's the transformation initiative you'd most want to accelerate in the next quarter?"

**Final line:**
> "We can have five machines set up and configured for your stack by end of next week. What's the right team to start with?"

---

## Appendix — FAQ & Hard Objections

### "We already use Copilot / Cursor"
> "Those are great for individual productivity. Claude Code is for team-level output — multi-file changes, test generation, the work that happens across files. Think of it as the difference between a faster typist and a faster thinker."

### "Our code is proprietary / IP-sensitive"
> "Claude Code runs locally. Your code never leaves your machine unless you explicitly use a remote context (which is opt-in). Enterprise agreements include data non-use provisions."

### "Our engineers won't trust AI code"
> "That's the right instinct — and it's exactly why the human-in-the-loop model matters. Claude Code proposes, humans approve. The goal isn't to replace engineering judgment; it's to remove the tedium so that judgment is applied where it matters."

### "How do we govern this at scale?"
> "CLAUDE.md is your governance layer. One file, version-controlled, reviewed by your architecture team. It defines what Claude Code can and can't do in your environment. Changes go through your normal review process."

### "What about hallucinations in code?"
> "Tests catch hallucinations. That's why Claude Code writes tests alongside code. A test that passes is a falsifiable claim about the code's behaviour. We saw it in the demo — new endpoint, new test, passing."

### "Can it handle our legacy Java monolith?"
> "Yes. Claude Code reads the codebase first. It's been used on Spring Boot applications, 15-year-old COBOL migrations, and everything in between. The older and messier the code, the more value it adds — because that's where engineers spend the most time just reading."

---

## Demo Troubleshooting

| Problem | Fix |
|---------|-----|
| Dashboard not loading | `source .env && python3 src/api.py` |
| Chat returns 503 | `ANTHROPIC_API_KEY` not in env. Run `source .env` |
| Chart not rendering | Browser console → likely a CORS issue, reload |
| `/forecast` endpoint missing | Run the live build demo beat first |
| Tests fail | `cd claude-fintechco-demo && source .env && pytest tests/` |

---

*Built with Claude Code · github.com/akshaykoul/claude-fintechco-demo*
