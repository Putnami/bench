# AGENTS.md

Putnami's reproducible benchmarks, public, so anyone can run them again and correct a subject.

Read `README.md`, then `METHOD.md`, then the `SPEC.md` of the category you work on.

## Rules

- Everything in this repository is in English.
- Nothing here names an internal repository, a private link or an unpublished finding.
- The repository states the method and the results, never how they came about: no history of iterations, no pilot or dry run, no cost, no status or plan. GitHub issues hold the state of the work.
- Only released versions of every subject, Putnami included, produce committed results. Dry runs, canaries and comparisons of branches write to `out/`, which is ignored, and are never committed.
- Raw results under `results/<campaign>/` are never edited after the run. A rerun is a new campaign or a partial update (`METHOD.md`, "Campaigns and partial updates").
- A number quoted in a document links to the results directory it comes from.
- A subject records its versions, its profiles and its reviewer in its README. Every profile uses only the framework's official plugins and documented options, never code written for the bench or from another subject.
- Results of two campaigns never share a table.
- No commit, pull request or document names an agent, a model or a session link as its author.
- Every change to `main` goes through a pull request.
