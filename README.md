# skills-hub

**Stop loading 200 skills into your agent's context window.**

skills-hub is a curated library of **188 sub-skills and 33 expert roles** for coding agents,
organized into 7 routing hubs. Your agent sees a tiny catalog (23 entries instead of 221)
and pulls full instructions only when a task actually needs them — progressive disclosure
at the library level.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CI](https://github.com/jmche/skills-hub/actions/workflows/ci.yml/badge.svg)](https://github.com/jmche/skills-hub/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-0.1.0-blue.svg)](VERSION)
[![Sub-skills](https://img.shields.io/badge/sub--skills-188-8A2BE2)](#whats-inside)
[![Roles](https://img.shields.io/badge/roles-33-FF69B4)](#whats-inside)
[![Hosts](https://img.shields.io/badge/hosts-7-4A90D9)](#hosts)
[![Repo size](https://img.shields.io/github/repo-size/jmche/skills-hub)](https://github.com/jmche/skills-hub)

[English](README.md) · [中文](README_zh.md) · [한국어](README_ko.md)

## The problem it solves

Dropping 200 raw skills into `~/.claude/skills` burns ~20K tokens of catalog on every
turn, still leaves the agent guessing which skill to use, and hand-wiring 7 different
host directories is error-prone. skills-hub fixes this with a hub-and-spoke layout:

```text
~/.agents/skills/
├── research/      ┐
├── scientific/     │  7 hubs — SKILL.md = small index (one line per sub-skill)
├── references/     │  full instructions live in <hub>/<name>/INSTRUCTIONS.md,
├── dev/            │  read on demand, never preloaded
├── data-ml/        │
├── docs-figures/   │
└── team/          ┘  33 expert personas, invoked by name or via subagent
```

- **Catalog cost**: 82,939 → 11,898 chars of host-visible descriptions (−86%)
- **On demand**: the hub index is read first; only the chosen sub-skill body is loaded
- **Single source of truth**: every host symlinks into `~/.agents/skills` — edit once,
  all agents see it; no per-host copies to drift

![Catalog before and after skills-hub](docs/img/catalog.svg)

## See it in action

**Routing — a protein lookup touches exactly one sub-skill:**

![Routing demo: catalog → scientific hub → uniprot-database → real UniProt API result](docs/img/demo-routing.gif)

**grounded-build (bundled as a submodule) — evidence-backed plans on a frozen SHA:**

![grounded-build demo: frozen snapshot → parallel investigations → cross-review → plan → isolated implementation](docs/img/demo-grounded-build.gif)

*(The routing GIF is fully real — real hub rules, real index rows, real frontmatter, real API response, captured on this machine; only the execution order is scripted. The grounded-build GIF is an illustrative walkthrough of its documented flow.)*

## Highlights

A few of the 188, to make it concrete:

| Skill | What it gives the agent |
|---|---|
| `scientific/alphafold2` | protein structure prediction from sequence |
| `scientific/scanpy` | full single-cell RNA-seq analysis workflows |
| `scientific/gnomad-database` | population variant-frequency lookups with proper API handling |
| `scientific/rdkit` | cheminformatics: descriptors, substructure search, reactions |
| `scientific/diffdock` | diffusion-based molecular docking |
| `scientific/opentrons-integration` | liquid-handling lab protocols |
| `references/pubmed-database` | literature search with rate-limit-aware E-utilities |
| `dev/ui-ux-pro-max` | 84 UI styles × 22 stacks for frontend work |
| `team/engineering-sre` | production incident review with an SRE's checklist |

## How this is different

| | Raw dump (200 dirs) | Awesome-list | skills-hub |
|---|---|---|---|
| Catalog cost | ~20K tokens every turn | — (links, not installed) | **~5K tokens, on demand** |
| Curation | manual | good reading list | **installed & routed** |
| Routing | agent guesses | — | **hub rules + cross-hub handoff** |
| Multi-host | hand-copy ×7 | manual | **one symlink each, idempotent** |
| Updates | re-download | manual | **one-line update** |

## Install

One command (clones to `~/.agents/skills`, checks out grounded-build at its upstream latest, asks which hosts to link, checks API keys):

```bash
curl -fsSL https://raw.githubusercontent.com/jmche/skills-hub/main/install.sh | bash
```

Interactive selection (pick hubs/skills one by one):

```bash
curl -fsSL https://raw.githubusercontent.com/jmche/skills-hub/main/install.sh | bash -s -- --select
```

Library only (for hosts like DSH that read `~/.agents/skills` directly):

```bash
curl -fsSL https://raw.githubusercontent.com/jmche/skills-hub/main/install.sh | bash -s -- --skip-hosts
```

Or via the npm ecosystem:

```bash
npx skills add jmche/skills-hub -s scientific -a claude
```

### Hosts

The installer detects installed coding agents and links the library into their skill
directories — purely additive symlinks, idempotent, never deletes your local skills:

| Host | Skills dir | Roles dir |
|---|---|---|
| Claude Code | `~/.claude/skills` | `~/.claude/agents` |
| Codex | `~/.codex/skills` | — |
| OpenCode | `~/.config/opencode/skills` | — |
| Cursor | `~/.cursor/skills` | `~/.cursor/agents` |
| Gemini CLI | `~/.gemini/skills` | `~/.gemini/agents` |
| GitHub Copilot | `~/.copilot/skills` | `~/.copilot/agents` |
| Hermes | `~/.hermes/skills` | — |

## What's inside

| Hub | Sub-skills | Covers |
|---|---|---|
| `research` | 14 | experimental design, statistics, grants, peer review, academic writing |
| `scientific` | 129 | structure prediction, genomics, 30+ databases, single-cell, cheminformatics, PK/PD, clinical, lab platforms |
| `references` | 21 | paper search, BibTeX, citation formats, patents, regulatory documents, document extraction |
| `dev` | 6 | frontend, UI/UX systems, cloud, GPU, agent harness |
| `data-ml` | 21 | polars/dask, time series, stats, deep learning, graphs |
| `docs-figures` | 12 + HyperFrames set | publication figures, slides, infographics, Mermaid, editorial diagrams, video and motion graphics |
| `team` | 33 roles | SRE, PM, Architect, QA, Security, … |

Plus 16 other top-level skills: `pdf`, `docx`, `xlsx`, `pptx`, `grill-me`,
`grill-with-docs`, `find-skills`, `skill-creator`, `workflow-skill-creator`,
`credentials`, `uv`, `generate-image`, `grounded-build` (git submodule),
`omc-reference`, `autoskill`, `product-self-knowledge`.

Each hub's `SKILL.md` carries the full sub-skill index with one-line descriptions and
routing rules (when to use this hub vs. a neighboring one).

## Upstream sources

Most skills are vendored from two upstream collections. Their files are kept identical
to upstream; the only structural change is that a sub-skill's `SKILL.md` is stored as
`INSTRUCTIONS.md`.

| Upstream | Skills here | Synced to |
|---|---|---|
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | 154 | followed automatically (see below), except the four skills with local changes |
| [google-deepmind/science-skills](https://github.com/google-deepmind/science-skills) | 38 | `6883275`, v1.2.1 (2026-09-14) |

Four K-Dense skills carry local changes on top of the upstream version and are synced by
hand. Each change was checked against the live service:

| Skill | Local difference |
|---|---|
| `references/literature-review` | adds `kernel.py` (OpenAlex search, citation-graph expansion, DOI and retraction checks, prose lint) and the citation-integrity rules that use it |
| `references/database-lookup` | ZINC is not offered (its endpoints redirect automated requests to a CAPTCHA page); DisGeNET documents the current API base and endpoints; Eurostat lists the accepted `format` values; gnomAD, GTEx and UCSC warn that a build or version mismatch returns wrong or empty data without an error; Open Targets points genetics queries to `opentargets-database` |
| `references/citation-management` | the Google Scholar install command pins `bibtexparser<2`, which `scholarly` needs in order to import |
| `references/pyzotero` | the example group library is a public one (`151202`) |

`docx`, `pdf`, `pptx` and `xlsx` come from
[anthropics/skills](https://github.com/anthropics/skills) under Anthropic's
proprietary terms in each skill's `LICENSE.txt`. `docx`, `pdf` and `xlsx` are synced
to `dbd4588` and also bundle the document scripts of
[NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) (MIT,
`LICENSE-HERMES.txt`): python-docx helpers and `{{token}}` templates; PDF creation,
form building, stamping, metadata, attachments, encryption, page images and OCR;
reference-aware row/column restructuring and CSV conversion for spreadsheets. Each
`SKILL.md` says which script to use for which task. Attribution for the remaining
skills is in [`LICENSE-NOTES.md`](LICENSE-NOTES.md) and
[`LICENSE-AUDIT.csv`](LICENSE-AUDIT.csv).

Four upstreams are followed automatically. The skills involved carry no local changes
(apart from the ncats-arax patch described below), and the `upstream-sync` GitHub workflow mirrors them once a day; a sync is pushed only
after `check.py` and the secret scan pass. [`upstreams.json`](upstreams.json) configures
them and [`upstreams.lock.json`](upstreams.lock.json) records the version each one is at.

| Upstream | Skills here | Follows |
|---|---|---|
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) (MIT) | the 150 skills listed in `upstreams.json`, across the hubs and top level; a skill upstream adds is included only once it is listed there | newest `x.y.z` version tag |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (Apache-2.0) | every skill under its `skills/`, as `docs-figures/<name>`; the entry point is `docs-figures/hyperframes` | newest `x.y.z` version tag |
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) (MIT) | `docs-figures/diagram-design` | latest commit on `main` |
| [tt-a1i/archify](https://github.com/tt-a1i/archify) (MIT) | `docs-figures/archify` | newest `x.y.z` version tag |

`scientific/ncats-arax` has a local patch, [`patches/k-dense/ncats-arax.patch`](patches/k-dense/ncats-arax.patch):
production ARAX 1.6.2 accepts only the `infores:retriever` provider, while upstream sends
`infores:rtx-kg2`. Each sync first runs a live imatinib → ABL1 query with the upstream copy
and keeps that copy when the query succeeds; otherwise it applies the patch and requires the
same query to succeed. While the patch is in use, the check repeats every day, so the skill
returns to the upstream copy as soon as upstream or the service is fixed. When ARAX is
unreachable, neither copy passes, so that day's K-Dense sync stops and nothing changes. The
query runs with a minimal environment (no tokens or API keys) and needs Python 3.10+.

The upstream license file (`LICENSE`, K-Dense's `LICENSE.md`, and diagram-design's `THIRD_PARTY_LICENSES.md`) is copied into
each of these skill directories. HyperFrames would otherwise install its own copies into
`~/.agents/skills` and `~/.claude/skills`; set `HYPERFRAMES_SKIP_SKILLS=1` (see
[`env.example`](env.example)) so that the skills from this library are the ones used.

## Updating

One line, from any directory:

```bash
curl -fsSL https://raw.githubusercontent.com/jmche/skills-hub/main/install.sh | bash -s -- update
```

Or inside the repo: `bash install.sh update` (git pull; grounded-build is checked out at its upstream latest, and the automatically followed upstreams arrive through the daily `upstream-sync` commits — `update --commit` runs the same sync locally and bumps the grounded-build pointer).
Also available: `hidden` (list non-published skills) · `enable <name>` (restore one) ·
`status` (what's installed and where).

## API keys

Many skills benefit from keys (OpenAlex, NCBI, Exa, OpenRouter, …). The full list with
signup links lives in [`env.example`](env.example). Copy the lines you need into
`~/.agents/.env` (or `.env` next to this README) and fill in the values.

The installer, `curl | bash` included, makes the existing `~/.bashrc`, `~/.profile` and
`~/.bash_profile`, `~/.zshenv` for zsh users, and Claude Code's `BASH_ENV` load
[`_scripts/load_env.sh`](_scripts/load_env.sh), which sources
`~/.agents/skills/.env`, `~/.agents/.env` and `~/.shell_env` (a later file overrides an
earlier one), and verifies that keys are visible under `bash -lc`. Open a new terminal
or agent session afterwards. Scripts of the skills maintained in this repository also
read the two `.env` files directly when a key is not in the environment.

## Design notes

- **C1 gate**: sub-skill dirs contain only `INSTRUCTIONS.md`, never a stray `SKILL.md` —
  so deep scanners (e.g. `npx skills`) cannot double-register 188 sub-skills as top-level.
- **Additive host links**: the installer never overwrites a host-local skill; it only adds
  links for skills the host is missing.
- **Private content stays private**: personal skills can sit next to the library and stay
  out of version control — a fresh clone never contains them.

## License

MIT for the library (routing hubs, curation, installer, tooling). Sub-skills curate
upstream content; attribution in [`LICENSE-NOTES.md`](LICENSE-NOTES.md) and the
machine-readable [`LICENSE-AUDIT.csv`](LICENSE-AUDIT.csv). Some sub-skills document
third-party tools (e.g. ProteinMPNN → MIT, OpenMS → BSD-3-Clause) — documents stay MIT;
the tools keep their own permissive licenses.

## Related projects

- [grounded-build](https://github.com/jmche/grounded-build) — repo-grounded implementation
  plans for coding agents (bundled as a git submodule)
- [agency-agents](https://github.com/msitarzewski/agency-agents) — source of the 33 role
  personas in `team/` (MIT)
