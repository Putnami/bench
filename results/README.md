# Results

One directory per campaign: `results/<date>-<category>-<label>/`, for example `results/<yyyy-mm-dd>-web-reference/`. A partial update of a campaign (`METHOD.md`, section 5) is its own directory, named after the campaign it joins: `results/<date>-<category>-<label>-update-<subject>/`.

Only campaigns on the reference machine, with released versions of every subject, are committed here, and only when every subject builds and passes parity, every pass exits 0, `invalid.csv` is empty and every VM passed its A/A test: a campaign is never published with a subject missing. A subject that does not run on the shared runtime of a campaign is not missing: its row says so (`METHOD.md`, section 2). Other runs write to `out/`, which git ignores.

## A campaign directory

| File | Content |
|---|---|
| `README.md` | The summary: what ran, the headline numbers with their ranges, every deviation from the method and why, where Putnami loses |
| `manifest.json` | The campaign's definition and every version (below) |
| `results.csv` | Every result, long format (below) |
| `summary.md` | Every KPI of every subject and profile, as the harness writes it |
| `invalid.csv`, `passes.csv` | The invalid passes and their cause; every pass with its duration and exit status |
| `aa.csv` | The A/A test of the machine; for a campaign on several VMs, `vms/<vm>/aa.csv`, one per VM, with `vms.json` |
| `machine.txt` | `lscpu`, kernel command line, isolated cores, Docker and system versions, as read on the machine (the first VM's, for a campaign on several VMs; `vms/<vm>/` has each VM's) |
| `rates.json` | The fixed rates of the campaign |
| `images/`, `parity/` | Each image's digest, size and versions; the parity check of each subject, profile and part |
| `load/` | Host load and the load generator's CPU, per pass |
| `raw/<subject>/<profile>/<scenario>/r<round>/` | The raw output of every tool, untouched |

## `manifest.json`

```json
{
  "campaign": "<yyyy-mm-dd>-web-reference",
  "category": "web",
  "spec_version": 1,
  "harness_commit": "<commit of this repository>",
  "machine": {
    "provider": "gcp",
    "type": "c4-highcpu-32",
    "threads_per_core": 1,
    "turbo_mode": "ALL_CORE_MAX",
    "zone": "<zone>",
    "cpu_model": "<lscpu model name>",
    "image": "<image name>",
    "kernel": "<uname -r>",
    "cmdline": "<kernel command line>",
    "docker": "<version>",
    "load_generators": { "wrk": "<version>", "oha": "<version>" }
  },
  "anchors": ["react-floor", "putnami-web"],
  "aa": { "subject": "react-floor", "route": "/", "passes": 10, "gap": 0.0, "passed": true, "spread": 0.0 },
  "subjects": {
    "<subject>": {
      "versions": { "<package>": "<version>" },
      "runtime": "<runtime and version>",
      "image": "<image digest>",
      "profiles": ["default", "minimal"]
    }
  }
}
```

## `results.csv`

One row per result:

```
campaign,category,subject,subject_version,profile,scenario,condition,item,kpi,round,value,unit,measured_at
```

- `condition`: `pinned` or `quota` for runtime scenarios, empty otherwise.
- `item`: the route, page, project or check the row measures.
- `round`: `1` to the number of rounds of its scenario, or `median`, `min` and `max` for the summary rows.
- `measured_at`: the date of the measure, which a partial update changes for its subject only.
