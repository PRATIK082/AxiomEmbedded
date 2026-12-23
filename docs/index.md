![AxiomEmbedded project overview](images/project-overview.png)

# AxiomEmbedded

**Open AI-Native Engineering Platform for Embedded & Cyber-Physical Systems**

A domain-aware engineering environment that connects specialist AI agents, engineering skills, lifecycle workflows, platform knowledge and validation tools. Use it from your preferred AI client or directly through the CLI and MCP interfaces.

[![CI](https://github.com/PRATIK082/AxiomEmbedded/actions/workflows/ci.yml/badge.svg)](https://github.com/PRATIK082/AxiomEmbedded/actions/workflows/ci.yml)
[![Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/PRATIK082/AxiomEmbedded/blob/main/LICENSE)
[![Skills](https://img.shields.io/badge/skills-292-16865b.svg)](https://github.com/PRATIK082/AxiomEmbedded/blob/main/skills/catalog.yaml)

## One engineering workspace, multiple domains

AxiomEmbedded supports work from early requirements through architecture, implementation, verification, validation and product maintenance. It is designed for both greenfield development and established codebases.

| Engineering knowledge | Execution and integration |
|---|---|
| Domain-specific skills and subskills | CLI and MCP interfaces |
| Specialist engineering agents | 10 AI client integrations |
| Standards metadata and project rules | Local tools and automation |
| Lifecycle workflows and templates | Validation checks and evidence manifests |
| Domain and platform profiles | Project-aware skill discovery |

## Repository snapshot

| Inventory | Count |
|---|---:|
| Skills | **292** |
| Specialist agents | **35** |
| Domains | **15** |
| Platforms | **27** |
| MCP tools | **43** |

The skill catalogue currently contains 230 `axiom-*` entries and 62 legacy-compatible entries. Each skill has its own maturity status; experimental and beta skills should be reviewed for suitability before being used in a production engineering workflow.

For a guided map of the repository folders, see [Repository structure](STRUCTURE.md).

## Architecture at a glance

```mermaid
flowchart TB
    A[Engineer / AI client] --> B[CLI · MCP · optional HTTP]
    B --> C[Context and workflow engine]
    D[Skills and specialist agents] --> C
    E[Domain and platform profiles] --> C
    F[Rules · standards metadata · templates] --> C
    C <--> G[Local engineering tools]
    C --> H[Project artifacts and evidence]
```

The project is designed around traceable engineering artifacts. Reports and AI-generated content support the workflow; they do not replace controlled project requirements, design records, reviews or test evidence.

## Choose your starting point

### Install and try it

```bash
uv tool install axiom-embedded
axiom doctor
axiom engage --domain automotive --platform mcu
axiom mcp --check
```

See [Installation](ecosystem/install.md) for pipx, optional HTTP transport and air-gapped setup.

### Connect an AI client

```bash
axiom install --client opencode
axiom install --client copilot
axiom install --client claude
```

AxiomEmbedded also supports Codex, Gemini CLI, Cursor, Cline, Aider, Kilo Code and OpenHands. See the [client compatibility guide](https://github.com/PRATIK082/AxiomEmbedded/blob/main/integrations/clients/MCP_CLIENTS.md).

### Explore skills

```bash
axiom skills list
axiom skills search "code review"
axiom engage --domain aerospace --platform mcu
```

Skills are maintained in one catalogue and discovered through rule-based groups and domain/activity facets. See [Skill Framework](SKILL_FRAMEWORK.md), [Authoring Guide](skills/AUTHORING_GUIDE.md) and [Skill Groups](skills/GROUPS.md).

## Engineering domains and platforms

**Domains:** generic embedded, automotive, aerospace, space, defense, industrial, robotics, medical, energy, rail, marine, telecom, IoT, consumer and semiconductor.

**Platforms:** MCU, MPU, SoC, MPSoC, FPGA, GPU, NPU and DSP, with bare-metal, RTOS, embedded Linux and mixed execution environments.

**Engineering activities:** requirements analysis and allocation, architecture, coding, code review, functional safety, cybersecurity, integration, verification, validation, debugging and maintenance.

Domain-specific processes remain separate where their standards, assurance objectives or evidence requirements differ.

## Build, validate and contribute

From a source checkout:

```bash
pip install -e ".[test]"
python -m axiom_cli repo validate
python scripts/skill_pipeline.py --check
python -m pytest -q
```

Contributions are welcome across skills, agents, domains, platforms, workflows and integrations. Start with the [Contributing Guide](https://github.com/PRATIK082/AxiomEmbedded/blob/main/CONTRIBUTING.md), review the [Roadmap](https://github.com/PRATIK082/AxiomEmbedded/blob/main/docs/ROADMAP.md), or [open an issue](https://github.com/PRATIK082/AxiomEmbedded/issues/new/choose).

!!! warning "Engineering assurance boundary"
    AxiomEmbedded provides engineering guidance and automation. Passing a check is not proof of safety, security, airworthiness, regulatory compliance or certification. Applicable standards, editions, independence and evidence must be established by the adopting project with qualified personnel.

**[View the source repository](https://github.com/PRATIK082/AxiomEmbedded)** · **[Read the full README](https://github.com/PRATIK082/AxiomEmbedded/blob/main/README.md)** · **[Contribute](https://github.com/PRATIK082/AxiomEmbedded/blob/main/CONTRIBUTING.md)**
