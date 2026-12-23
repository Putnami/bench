# Method

This method applies to every category. A category's `SPEC.md` adds its workload, its scenarios and its reference level of protection.

## 1. What a result is

A result is one KPI ([KPIS.md](KPIS.md)) of one subject, in one profile and one scenario, measured in one campaign. Results are compared only within one campaign (section 5).

## 2. Subjects and profiles

- A subject is one stack, a framework or a tool, implementing its category's workload, in `<category>/subjects/<subject>/`. Its README gives the versions it runs, how its image is built, the profiles it has, and who reviewed it.
- **Released versions only**, for every subject, Putnami included. Lockfiles are committed; the manifest records every image by digest.
- A subject is written the way its framework's documentation shows: its router, its validation, its data access, its deployment. The maintainers of each framework or tool are notified and invited to review and improve their subject, at the latest when its category's first campaign is published (section 6). A fix to a subject is a pull request like any other.
- **Runtimes.** A campaign runs its subjects on their first runtime or on one shared runtime. Its manifest says which.
  - **First runtime** (the default): each subject runs on the runtime its framework's deployment documentation presents first. A framework that runs on one runtime only runs on it: Putnami runs on Bun, and does not run on Node.js. Where the subjects of a category run on several runtimes, the category has a floor subject on each, so the results separate the runtime's share from the framework's.
  - **One shared runtime**: every subject runs on the runtime the campaign names, so the runtime no longer separates them. A subject whose first runtime is another one runs as its variant `<subject>-<runtime>`, for example `next-bun`: the same sources, the same lockfile and the same profiles. The variant follows, in this order, the framework's own documentation for that runtime, the runtime's own guide for the framework, or else the framework's documented deployment with its server started by that runtime. It builds as its subject does, unless the documentation it follows sets a build for that runtime (a preset, an adapter); its README names that documentation. Nothing is written for the bench to make a framework run there. The floor is the category's floor subject on that runtime.
  - **A framework that does not run on the shared runtime** is a result, not a missing subject: its variant fails to build, to start or to pass parity. The campaign's README gives the step that fails, its error and the issue that tracks it, and every table shows the subject's row as "does not run on <runtime>". The row is never filled from another campaign.
  - Outside a shared-runtime campaign, the bench never moves a subject to another runtime on its own initiative; a maintainer may ask for one, as for any correction (section 6).
- **Profiles:**

| Profile | What it is |
|---|---|
| `default` | What the framework's official starter and documentation produce, unchanged: the subject as shipped. It is measured and reported, but never compared head to head with a subject that does less work on each request. |
| `minimal` | For a subject that does work on each request beyond the page by default (protections, a request log, compression, an `ETag`), the same subject with the work its category's `SPEC.md` leaves out of the floor pair turned off, through documented options only. Everything else stays as the framework ships it. It is the subject's side of the floor pair. In `api`, it is the floor of a stack that keeps an async request context or has its own request objects. |
| `bare` | For a subject with a `minimal`, the same subject with more of its own work off, through documented options only. The category's `SPEC.md` says what it turns off, and whether `bare` is a floor or a diagnostic. In `api`, it turns the async request context off too, and is the floor of a stack with no async request context, such as Bun, Elysia and Hono. In `web`, it prices the framework's own work: a diagnostic, measured and reported, never compared head to head. |
| Ladder rungs | Putnami's profiles between its floor and its `default`, and beyond it: each rung adds one layer of operability (protections, a request log, telemetry) to the rung below, through documented options only. The difference between two rungs is the cost of one layer. The category's `SPEC.md` lists the rungs and their options. |

- **No feature is written for the bench.** Every profile uses only what its framework ships and documents. A feature written by hand, or a plugin set up by the bench, can cost a framework more than its users pay, so the bench prices a feature only where the framework ships it: on Putnami's ladder.
- **A comparison pairs profiles with the same features.** Both sides do the same work on each request, and nothing more: no protection, request log, telemetry, request id or content negotiation on one side only. Two tables make a comparison:
  - **Floor pair:** each subject at its floor (`minimal`, or `bare` where the category's `SPEC.md` makes it a floor) against a subject that does none of that work by default (its `default`, or its own `minimal`).
  - **Ladder:** Putnami's rungs, each against the rung below. It answers what making a service operable costs, per request and per layer.

  Each category's `SPEC.md` lists its pairs, and any work one side of a pair does that the other does not.

- **Features are measured, not declared.** Black-box probes (the `features` KPIs) run on every subject and profile, and report each behavior as present or absent in that profile.

## 3. The reference machine

Published numbers come from one machine definition. Any machine runs the harness; only this one produces results that are committed.

| Item | Value |
|---|---|
| Machine | Google Cloud `c4-highcpu-32`, one thread per core (`--threads-per-core=1`: 16 physical cores visible, no SMT sibling), all-core turbo frequency fixed (`--turbo-mode=ALL_CORE_MAX`) |
| System | Ubuntu 24.04 LTS, the kernel and Docker the campaign's manifest records |
| Cookbook | [machines/gcp-c4.md](machines/gcp-c4.md) |

Core layout:

| Cores | Use |
|---|---|
| 0-1 | System, Docker daemon, interrupts, harness |
| 2-5 | The service under test: core 2 at 1 CPU, 2-3 at 2 CPUs, 2-5 at 4 CPUs. No timer tick, RCU callback, interrupt or system service runs there (`nohz_full`, `rcu_nocbs`, `irqaffinity`, systemd `CPUAffinity`); the scheduler still balances the service's threads across its cores |
| 6-9 | Load generator |
| 10-13 | PostgreSQL (`api`); idle otherwise |
| 14-15 | Probes and browser (feature checks, page loads) |

**A/A test.** Before each campaign, an anchor of the category, profile `default`, serves one route at saturation 10 times: `react-floor` the page `/` of part A in `web`, `bun` the route `get` in `api`. Each pass runs on a fresh container, labelled A and B in turn. A result is the median of its rounds, so the test compares two medians, as the campaign compares two subjects. The campaign proceeds only if the gap between the median CPU time per request of the A passes and of the B passes, `|median(A) - median(B)| / median`, is at most 3 %. Otherwise the machine is replaced (a new VM, or a bare-metal C4) and the test runs again. The spread of the passes, `(max - min) / median`, is reported with the gap: it shows the noise of one pass, which a median absorbs.

**Machines that never produce reference numbers:** laptops (heterogeneous cores, Docker inside a VM, thermal limits) and shared cloud containers (CPU model and neighbors unknown). They serve to develop the harness and to compare two variants run interleaved in the same session.

## 4. Measuring

- **Isolation.** The service runs in Docker, pinned to its cores with `--cpuset-cpus`, with `--memory=1g`. The second condition, `quota`, gives the service `--cpus=N` over the four service cores, as container platforms do. Headlines use the pinned condition; a subject whose ranking changes between the two conditions is reported with both.
- **Load at saturation** (closed loop): wrk, one thread per generator core (4), 64 keep-alive connections. Per route: one request alone, then a 5 s warm-up, then a wait until the service is idle, then 20 s measured. The request alone fills a cache on one miss, so the warm-up and the window load a filled cache; a route that varies per user gets one request per user instead, 16 at a time, and wrk's threads go through the users in turn. The wait lets the service finish the warm-up's last requests, so their CPU time stays out of the window. Where a category's subjects count their data fetches, the window reports them per answer: a cache measured as hits shows that it served hits.
- **Load at a fixed rate** (open loop): oha with latency correction, 20 s per route, at the campaign's fixed rate for that route (section 5). At the end of the window, oha waits for the requests in flight. oha keeps no body: one answer after the window is checked for its shape, and the window's answers must average its size within 2 %. Latency is quoted only from fixed-rate runs: a closed loop hides queueing.
- **No compression** unless a scenario asks for it.
- **CPU time per request.** The service container's cgroup `cpu.stat` `usage_usec`, read before and after the measured window, divided by the answers with the expected status in that window.
- **Validity.** Every answer is checked: its status, and the shape of its body on a sample. One unexpected answer, one socket error, or a load generator above 80 % of its cores invalidates the pass. Each pass records the host load (`uptime`) and the CPU used by the load generator, and by PostgreSQL in `api`.
- **Rounds.** Each scenario has its number of rounds, set by its category's `SPEC.md`: five for the load at saturation, which gives the headline KPI; fewer for the scenarios whose results vary less; one for a check whose answer is a fact, such as a header, a `304` or an answer for the wrong user. Within a round every subject runs once; the order rotates by one each round. Each result is the median of its rounds, reported with its minimum and maximum.

## 5. Campaigns and partial updates

- **A campaign** is the set of results measured under one definition: machine type and CPU model, system image and kernel, Docker, PostgreSQL (`api`), load generators, harness commit, spec version and runtimes (first, or one shared runtime: section 2). The manifest records each. If any of them changes, a new campaign starts; results of two campaigns never share a table.
- **Anchors.** Each category has anchor subjects that run in every round of a campaign: `react-floor` and `putnami-web` for `web`, `bun` and `putnami-ts` for `api`.
- **A campaign on several VMs.** A campaign may run its rounds in parallel, one or more rounds on each VM. Every VM has the campaign's definition (above), runs the A/A test and passes it. Every VM runs its fixed-rate passes at the same rates.
- **Fixed rates.** The category's `SPEC.md` sets the rule that gives a fixed rate, not its value. A campaign computes its rates once, before its rounds, on one VM of the reference machine, from a `runtime` round of every subject, by that rule. The campaign publishes them with its results (`rates.json`), and its manifest records them. Two campaigns may run at different rates, so their latencies are not compared. A partial update runs at the rates of its campaign. The manifest records each VM and its A/A test.
- **A partial update** measures, inside an existing campaign, a new version of a subject, a corrected subject, a new subject, or a new scenario. It runs the subject and the anchors, interleaved, for the rounds of each scenario. It is accepted if every anchor's medians are within 3 % of the campaign's; otherwise a full campaign runs. A result is never rescaled to fit a campaign.
- **Freshness.** Every result row shows its subject's version and the date it was measured. A competitor's new release is measured within four weeks; an older row is marked stale.

## 6. Publishing

These rules hold for every article or page that quotes this repository.

1. Every claim names its KPI, scenario, profile and campaign, and links to the results. A claim that compares subjects on two runtimes names both, and gives the runtime's share that the floor subjects measure (section 2). A claim from a campaign on one shared runtime names that runtime.
2. A performance headline compares profiles with the same features (section 2): the floor pair, or two rungs of the ladder. `default` is quoted as shipped, never head to head with a subject that does less work.
3. Choosing the topic is fine; choosing within it is not. An article on caching may leave part A out; an article on server rendering shows every subject of the `web` category.
4. Every article says where Putnami loses and why, with a link to the work that addresses it.
5. **Every framework and tool measured is notified, and its maintainers' advice improves its subject.** When a category's first campaign is published, at the latest, an issue opens on the repository of each framework or tool it measures, or a discussion where its contributing guide asks for one. It links the subject, the category's `SPEC.md`, this method and the results, asks whether the subject is written and tuned the way its documentation recommends, and welcomes any correction or optimization. No deadline closes the review: a recommendation is welcome at any time. It is applied within the rules of the profile it concerns (section 2); one that no profile admits is recorded in the subject's README, with the reason. The subject's README links the issue, and names its reviewer once a maintainer has reviewed it.
6. **A publication can precede that review.** It says which subjects a maintainer has reviewed, and that every subject is open to correction, with a link to its issue. A correction to a subject, once merged, is measured as a partial update of the campaign (section 5) within four weeks, and the publication is updated: the new numbers, the date, and what changed in the subject. The earlier results stay in their campaign directory. A correction that changes a headline is stated at the top of the publication.
7. No composite score, and no claim broader than the data ("the fastest framework").

## 7. Results

The layout of a campaign directory, its manifest and its long-format results are in [results/README.md](results/README.md).
