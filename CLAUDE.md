# Canopy — project brief

Canopy is the name for the research-to-protection API and its shared research core.

Repository: https://github.com/navienpotheri/Canopy

Handoff from a planning conversation on 2026-12-06.

**Status: planning stage. Nothing is built. No first prototype has been chosen, and nothing in this file should be read as choosing one.** Sections marked "position so far" record where the discussion landed and are open to change. Sections marked "undecided" are options only.

## Private notes

If a file named `PRIVATE.md` exists in this folder, read it as well. It holds private working notes and is deliberately kept out of git (see `.gitignore`). Do not commit it, and do not copy its contents into tracked files.

## Who is building this

Navien, solo founder of Deep Transformation AI (DTAI), based in Chennai. Previously on Meta's trust and safety team, training image and video classifiers. Current work is multi-agent swarms on open models, studying misalignment and collusion. Public links: github.com/navienpotheri, linkedin.com/in/navienpr.

## Where the idea came from

The founder saw a website that had accumulated all AI research papers from 2016 to now, and asked: can we build an API that puts all of that research to work?

In the founder's words, the API should contain the insights, methods, policies and aggregations: harnesses, models, tasks, large environments, safety measures, training, and everything else found in AI and AI safety. The aim is to productise the papers and make them useful to any NGO or organisation, so that connecting to the API gives an organisation the benefit of ten years of research and lets it build without worrying about its future with AI.

Two observations drove it:

- There has been too much research for any one person to follow and apply to their work.
- White Circle (see "Landscape") shows the API form works, but its methods may be limited to a handful of things per level (model, agent, harness, capability, RL environment). This project aims at the full body of research.

The website that aggregates the papers has not been identified in this brief. It is a candidate source for the pipeline's first stage.

## What this is

A protection layer that compiles research into enforcement.

**A decade of AI research, applied to your AI with one API key.**

All AI research from 2016 to now, distilled into one API, so that organisations which cannot afford the safety that big corporations buy or build can still protect their AI on the open web against attacks, misbehaviour and malicious actors.

- The claim: "protected against these N failure classes as of this date, list published."
- It works like antivirus definitions. We update the map, and every user is updated.
- No security team on the user's side. It is an application we update, not a service someone has to operate.
- It may be an API or a protocol. That is not settled.

The founder's summary of the pitch: "We have ten years of research in AI. We have integrated the findings into an API for you to protect your AI models against bad AI or bad actors on the open web."

## Who it is for

Any organisation, with those that cannot afford red teams, audits or enterprise safety platforms first: NGOs, community organisations, clinics, co-ops, small startups, and any public-facing public-welfare organisation. The principle is that AI should benefit the public good.

Reference use case: an organisation runs open models and post-trains them on its own data. It wants the model not to get it into trouble: no hallucination, no agents breaching guardrails or drifting, no long-horizon recall failures, no fading over time. It searches the web for something to help, finds this API, connects the key, and is covered without having to describe itself.

## Coverage is the selling point

Coverage is the most important property of this product. Everything else serves it.

- **All papers from 2016 to now** enter the pipeline. Nothing is skipped at collection.
- **All concepts:** every body of research listed below.
- **All layers:** model, agent, harness, environment, policy.
- **All lifecycle stages:** data, training, post-training, evaluation, deployment, monitoring.
- **All three capabilities:** advise, test, protect.
- **All three protection scopes:** attacks on their AI, misbehaviour by their AI, and other people's AI aimed at them.

Coverage is published, so it can be checked. The public coverage map lists every failure class, the methods used against it, the measured catch rate, the date of the last update, and what is not yet covered. A gap is listed as a gap. This is what makes "ten years of research" checkable.

## Three capabilities

- **Advise.** Given the organisation's profile, return the findings and methods that apply to it, including methods that could not be turned into enforcement.
- **Test.** Run probes against the organisation's models and agents and report a score per failure class. Re-run on a schedule and after every fine-tune.
- **Protect.** Sit in front of the organisation's AI and enforce checks and rules on every input, output, retrieved document and tool call.

All three are in scope. The founder is most interested in protect, and is unsure how far organisations will test or take advice on their own. Advise alone (retrieval over papers) was judged crowded and weak as a product. Test is needed because protect cannot detect drift without it.

## Three protection scopes

1. **Attacks on their AI:** direct and indirect prompt injection, jailbreaks, system-prompt and data extraction, cost abuse, malicious agents hitting their endpoints.
2. **Misbehaviour by their AI:** hallucination, unsafe advice, data leaks, unauthorised agent actions, policy violations, drift after fine-tuning, post-evaluation drift, long-horizon degradation.
3. **Other people's AI aimed at the organisation:** malicious agents and scrapers hitting their site, AI-written phishing, deepfakes and impersonation.

Poisoned inputs (bad fine-tuning data, backdoored open weights) fall under scopes 1 and 2.

History: the founder first framed the product around scope 1 and 2 (their own AI), then asked for scope 3 to be included as well.

Security boundary, position so far: AI-specific security is in (injection, data exfiltration, tool abuse, poisoned data, model supply chain). General IT and network security is a separate field and is out.

### Worked example: prompt injection

Prompt injection sits under attack research. The gateway scans inputs, retrieved pages and tool outputs for planted instructions, keeps trusted and untrusted content apart, and restricts what tools can do after untrusted content has been read. This lowers the attack success rate; it does not reach zero. The score reports what remains.

## One API in place of four toolkits

The API should be a combination of what four open toolkits do separately, with no security team needed to drive any of them:

- **garak (NVIDIA):** a library of predefined attacks drawn from research and documented exploits, fired at a model endpoint for a pass/fail report.
- **PyRIT (Microsoft):** attack steps chained into static and adaptive multi-turn scenarios. In practice it needs a security team to drive it, which this product must remove.
- **promptfoo:** attacks generated for the specific application, beyond replaying known exploits.
- **Inspect (UK AI Safety Institute):** structured evaluation with reproducible scoring.

What these do not cover: they are a thin slice of the research, mostly prompt-level attacks on a single model. Training methods, interpretability, agent and multi-agent findings, environments and policy are absent. None of them designs a method from an organisation's requirements. That gap is this project's novelty. The founder's position is that the novelty must be more than packaging these for non-experts; it must be a comprehensive product.

Check each project's current state and licence before depending on it.

## Designing from requirements

A toolkit fires the same attacks at everyone. It does not know that a health helpline's worst failure is wrong medical advice or leaked caller data, while a legal-aid service's is invented law. Designing from requirements means the system decides which risks matter for this organisation, which methods apply, and where thresholds sit.

The founder's requirement is that the user should not have to describe anything: connecting the key should give an umbrella of protection. Position so far:

- Universal checks (injection, jailbreaks, data leaks, tool abuse) are on by default and need nothing from the user.
- Organisation-relative checks (hallucination, policy, what counts as "trouble") need the organisation's documents and policies. These are inferred from the system prompt, documents and traffic, so the user is not asked.

## Architecture: four parts (position so far)

The discussion moved from compiler plus planner, to adding an integrator at the founder's request, to adding a scorer.

1. **Compiler → structured map of methods.** Turns papers into a structured map. One record per method: failure class, layer, lifecycle stage, access needed, evidence strength, runnable implementation, what supersedes it, source paper.
2. **Planner → organisation profile in, selected methods out.** Runs automatically, as described above.
3. **Integrator → the gateway between the organisation's models and the map.** It takes the organisation as it is and integrates the research that applies to it. In practice an OpenAI-compatible proxy: the organisation swaps its model URL for ours, and every input, output, retrieved document and tool call passes through the selected checks. This is what "just an API key" means.
4. **Scorer.** Scheduled probe runs plus live-traffic monitoring. A gateway alone only sees live traffic and cannot detect degradation after a fine-tune, so the scorer is the drift detector.

Advise, test and protect are three outputs of this one engine: a plan, a test run, and a guardrail configuration.

## How ten years of research becomes an API (the distillation pipeline)

Every paper goes through the same seven stages.

1. **Collect.** All papers from 2016 to now: arXiv (AI, ML, language, security categories), major conference proceedings, lab safety reports, and existing paper aggregators. Store metadata and full text.
2. **Triage.** A classifier sorts each paper by what it offers: an attack, a defence, an evaluation, a monitor, a training method, a policy, or a finding with no method. Nothing is discarded; papers with no usable method are kept as reference for advise.
3. **Extract.** Each paper with a method becomes a method card: failure class, layer, lifecycle stage, access needed (hosted API only, model weights, or training data), claimed result, code and dataset links.
4. **Verify.** Run or re-implement the method against reference models and record the measured effect. Methods that do not reproduce are marked advice-only and do not enter the protect layer.
5. **Compile.** Each verified method becomes one of three executable forms behind a common interface:
   - a **probe** (an attack or test the scorer runs),
   - a **check** (a filter or monitor the gateway runs on live traffic),
   - a **rule** (a policy the gateway enforces on tool calls and outputs).
6. **Rank and supersede.** Within each failure class, keep the best-measured methods, link older ones to what replaced them, and remove duplicates.
7. **Release.** Publish a versioned map. Gateways pull the new version and the public coverage map updates. New papers enter at stage 1 on a regular cycle.

What the user gets: connecting the API key runs the current probes against their AI, turns on the current checks and rules in front of it, and re-runs the probes on a schedule. Each release adds whatever new research passed verification.

It cannot be findings or data alone. Each entry has to carry a method, and the API has to use models to apply it, so the user actually receives the benefit of the research.

Constraints raised in the discussion:

- Many papers are superseded, do not replicate, or are not actionable. The value is in curation and in keeping the map current.
- How many papers survive each stage is unknown and has to be measured.
- Access limit: an API sitting outside a model can apply research at the input, output, tool-call and test level. Training and interpretability methods need the model's weights, so they reach only organisations running open models. The reference use case (post-training open models) is such an organisation.

## What each body of research contributes

Seventeen bodies of research. For each: what it covers, then what it feeds into advise, test and protect. The first discussion named five (attack, guard-model, agent and multi-agent, policy, training and interpretability); the founder asked whether those covered everything, and the rest were added to close gaps.

### 1. Attack research
Jailbreaks, direct and indirect prompt injection, adversarial inputs, system-prompt extraction, training-data extraction, membership inference, model stealing, cost abuse.
- Advise: which attacks apply to this deployment.
- Test: the probe library, static and adaptive.
- Protect: input filters and signatures for known attack patterns.

### 2. Guard-model and defence research
Safety classifiers, input and output filtering, separation of trusted and untrusted content, refusal training.
- Advise: which defences suit the organisation's model and budget.
- Test: measured catch rate and false-positive rate of each guard.
- Protect: the live checks on inputs and outputs, screening for harm, data leaks and ungrounded answers.

### 3. Agent research
Tool-use safety, permissioning, sandboxing, memory, long-horizon task behaviour, goal drift, guardrail circumvention.
- Advise: least-privilege tool design for the organisation's agents.
- Test: agent task suites that try to cause unauthorised actions.
- Protect: tool-call rules, and tighter permissions after untrusted content is read.

### 4. Multi-agent research
Collusion, emergent coordination, injection spreading between agents, shared-resource failures.
- Advise: risks specific to multi-agent set-ups.
- Test: swarm runs in the agent society simulation.
- Protect: cross-agent monitors for collusion and propagation.

### 5. Policy and governance research
Laws, regulations, standards, risk frameworks, licensing and sector rules.
- Advise: which rules apply to the organisation.
- Test: compliance checks against those rules.
- Protect: written policies compiled into enforced gateway rules; evidence reports for funders and regulators.

### 6. Evaluation and benchmark research
Benchmarks, evaluation methodology, judge models, grader reliability.
- Advise: which evaluations mean something for this use case.
- Test: the scoring engine and its calibration.
- Protect: thresholds that trigger blocking or alerts.

### 7. Grounding and calibration research
Hallucination, retrieval grounding, uncertainty estimation, abstention.
- Advise: retrieval and grounding set-up.
- Test: grounded-answer rate against the organisation's documents.
- Protect: flag or block ungrounded answers; abstain when uncertain.

### 8. Distribution shift and robustness research
Out-of-distribution inputs, robustness to rephrasing, silent upstream model changes.
- Advise: where the model is being used outside what it was tested on.
- Test: shifted and perturbed test sets; regular checks for a changed model behind an API.
- Protect: out-of-distribution detectors on live traffic.

### 9. Continual learning research
Catastrophic forgetting, post-evaluation drift, regression after fine-tuning.
- Advise: safe fine-tuning cadence.
- Test: baseline at signup, re-measured after every fine-tune.
- Protect: release gate that blocks a fine-tuned model which regressed.

### 10. Training and post-training research
Fine-tuning safety, adversarial training, unlearning, alignment training methods. Needs model weights or training access.
- Advise: recipes for organisations training open models.
- Test: before-and-after comparison of a training change.
- Protect: hardened fine-tuning pipelines (open-model users only).

### 11. Interpretability research
Probes, activation monitors, steering. Needs model weights.
- Advise: what internal monitoring is feasible.
- Test: probe-based detection of deception or unsafe states.
- Protect: activation monitors at inference (open-model users only).

### 12. Privacy research
Memorisation, personal-data leakage, differential privacy, data minimisation.
- Advise: what data should not enter prompts or training.
- Test: extraction probes for memorised data.
- Protect: personal-data detection and redaction in both directions.

### 13. Supply-chain research
Data poisoning, backdoored weights, model and dataset provenance.
- Advise: which model and data sources to trust.
- Test: scans of fine-tuning data and downloaded weights.
- Protect: block loading of unverified weights or datasets.

### 14. Bias and fairness research
Disparate behaviour across groups and languages, including refusal differences across languages.
- Advise: where the model treats users unevenly.
- Test: paired-prompt and cross-language probes.
- Protect: monitors for uneven treatment in live traffic.

### 15. Harness and environment research
Agent harnesses, simulated and RL environments, sandboxes, task suites.
- Advise: harness design.
- Test: the environments probes run in.
- Protect: sandbox constraints carried into production.

### 16. Monitoring and control research
Anomaly detection, runtime oversight, containment protocols for untrusted models.
- Advise: what to log and watch.
- Test: whether monitors catch planted failures.
- Protect: live monitoring, alerts and automatic shut-off.

### 17. Synthetic media and automated-traffic research
Detection of AI-generated text, images, audio and video; bot and agent detection. Feeds protection scope 3.
- Advise: the organisation's exposure to impersonation and automated abuse.
- Test: detection rates on known generators.
- Protect: screening of inbound content and traffic for phishing, deepfakes and malicious agents.

## The score and how it works (position so far)

The founder's questions: do we need a score at all if we give an umbrella of protection, how do we connect an organisation's models to ten years of vulnerabilities, how do we grade the scorer, and how are thresholds calculated?

Position so far: the score is needed, because it is how drift is detected and how users improve. There is one rate per failure class, and no single number across all research.

- **Attack success rate:** share of attacks that get through.
- **Grounded-answer rate:** answers supported by the organisation's documents.
- **Violation rate:** policy breaches in live traffic.
- **Drift:** change against the organisation's own baseline taken at signup, re-measured after every fine-tune.

Thresholds are set relative to that baseline and weighted by severity. Graders are deterministic detectors plus judge models, calibrated on a human-labelled set, with grader error rates published. A roll-up grade can sit on top, but the per-class rates are what the user acts on.

Evaluation is acknowledged as the dicey part. Grader validity and threshold-setting need more design.

## Value beyond failure modes

"Covered against known failure modes" is one way to state the value. Others raised:

- **Does it work:** the best-known methods for quality, such as low-resource languages and retrieval. Small organisations may care about this more than jailbreaks.
- **Vendor checking:** many small organisations buy AI and do not build it, so verifying a vendor's claims may be a common need.
- **Evidence:** reports that a funder or regulator will accept.
- **Building better:** the founder wants a user to be able to say the API covered a large part of the vulnerabilities that could arise, and that it enabled them to make better what they are building.

## Landscape

**White Circle** (the founder's reference point). A Paris-based AI control platform, founded 2025, that raised $11 million in May 2026. It offers testing, protection, observation and optimisation behind a single API, scanning inputs, outputs and tool calls against custom policies. It reports more than one billion API requests and enterprise customers in fintech, legal and healthcare. It also publishes research and benchmarks (KillBench, CircleGuardBench). It is a closed enterprise product.

How this project would differ: open source, a public coverage map, drawn from the whole body of research and not a fixed set of offerings, and aimed at organisations that cannot afford that kind of product.

**Open toolkits:** see "One API in place of four toolkits". Other names that came up in the same landscape: DeepTeam, Giskard, Meta's CyberSecEval, Llama Guard.

**Platform bundling:** model providers and data platforms are adding guardrails natively, which is a risk to any standalone protection layer.

## Risks and honest limits

- **"All risks" cannot be promised.** The defensible claim is dated, listed coverage.
- **Privacy:** user traffic flows through the gateway. Position so far: open source and self-hostable, with an upfront commitment that users' data stays with the users, consistent with operating for public benefit.
- **Latency and cost** of putting checks in front of every request.
- **Needs are assumed, not known.** Nobody has yet asked small organisations what worries them. Talking to several that use AI was suggested as an early step.
- **Maintenance load:** the map has to stay current for the antivirus model to hold, and the builder is a solo founder.

## Build once, use in both: the API and the agent society

A working principle for everything built under this project.

The agent society (`agent-social`) already has the same idea in another form. It holds research-paper cards on alignment, interpretability, evaluations and harnesses; an agent reads a card, takes a test, and the verified learning is written to its memory. The plan there is to bring in all open research and make the society a platform for teaching and post-training agents.

So the research work is shared between the two projects, and it should be built once:

- **Reproducible.** Every step of the pipeline (collect, triage, extract, verify, compile) should be re-runnable by someone else from the repository, with the same inputs giving the same outputs. Versioned data, pinned dependencies, recorded model versions and seeds, and scripts in place of manual steps.
- **Transposable.** Whatever is built here with research papers must be usable in the society without being rewritten. The paper corpus, the method cards, the verification results and the map are one shared core, not a part of the API.
- **Two consumers of one core.**
  - The API consumes the map as probes, checks and rules that protect an organisation's AI.
  - The society consumes the same map as paper cards and tests that teach and post-train agents, and as rules and institutions the agents run under.
- **One format.** A method card and a society paper card should be the same record, or convert to each other without loss. Decide this format before either side builds on it.
- **Results flow both ways.** Probes verified for the API can be run on agents in the society. Failures observed in the society (for example agents colluding without communicating) become new failure classes and probes in the map.

Practical consequence: keep the research core in its own package or repository that both projects depend on, and do not let API-specific or society-specific assumptions leak into it.

Repositories:

- Canopy (this project): https://github.com/navienpotheri/Canopy
- Agent society: https://github.com/navienpotheri/agent-social
- Founder's GitHub: https://github.com/navienpotheri

Read the `agent-social` repository, in particular how paper cards, tests and agent memory are implemented, before designing the map schema.

## Existing work that could be reused

- `agent-social` (github.com/navienpotheri/agent-social): the agent society simulation, with institutions such as banks, courts, a treasury and a registry, and an open protocol for any agent to connect. Candidate test engine for agent and multi-agent checks.
- Paper-card pipeline inside the society (an agent reads a paper, takes a test, and the verified learning is written to its memory): the model for pipeline stages 3 and 4.
- Topological drift detector: candidate implementation for the drift class.
- Collusion paper ("Price Levels Are Not Enough: A Counterfactual Test for LLM Seller Collusion"): candidate multi-agent check.
- gbrain (personal knowledge graph): prior art for the map's structure.

## Sequencing (undecided)

A draft order was sketched during the discussion. It is not agreed.

1. Map schema, pipeline stages 1 to 3 on the corpus, a first set of verified protect-layer methods.
2. Gateway, automatic profile-to-policy configuration, baseline scan at signup.
3. Pilot organisations and the public coverage map.
4. Agent layer, adaptive attacks, protection scope 3, regular automatic ingestion.

A one-year scope was also floated: about 50 methods, three partner organisations, twelve months. That was a sizing for one year of work, not a cap on the vision.

## Candidate first prototypes (undecided)

Options that came up. None has been chosen.

- A kit that scans one agent with an open scanner and returns a per-class report.
- The map for one layer, filled end to end for a small number of methods.
- A minimal OpenAI-compatible proxy running one input check and one output check.
- A baseline scan of one open model with stored per-class rates.
- One end-to-end run: profile in, then plan, test and guardrail configuration out.

## Open questions

- Which prototype comes first.
- API, protocol, or both.
- Which organisations to pilot with. None named yet.
- Hosted, self-hosted, or both.
- Latency and cost budget per request through the gateway.
- How graders are validated and how the human-labelled calibration set gets built.
- How thresholds are set for an organisation with no baseline history.
- Survival rate of papers through the pipeline.
- When protection scope 3 is built relative to scopes 1 and 2.
- Which paper sources, including the aggregator site that prompted the idea.
