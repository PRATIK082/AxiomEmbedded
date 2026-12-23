[![AxiomEmbedded project overview](https://raw.githubusercontent.com/PRATIK082/AxiomEmbedded/main/docs/images/project-overview.png)](https://github.com/PRATIK082/AxiomEmbedded)

# AxiomEmbedded

**Open AI-Native Engineering Platform for Embedded & Cyber-Physical Systems**

[![CI](https://github.com/PRATIK082/AxiomEmbedded/actions/workflows/ci.yml/badge.svg)](https://github.com/PRATIK082/AxiomEmbedded/actions/workflows/ci.yml)
[![Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![Skills](https://img.shields.io/badge/skills-292-16865b.svg)](skills/catalog.yaml)
[![skills.sh](https://skills.sh/b/PRATIK082/AxiomEmbedded)](https://skills.sh/PRATIK082/AxiomEmbedded)
[![MCP tools](https://img.shields.io/badge/MCP_tools-43-16865b.svg)](axiom_mcp/server.py)
[![AllMCPs Verified](https://allmcps.com/api/badge/axiomembedded)](https://allmcps.com/mcp/axiomembedded?verify=97940e0b-14e3-4221-b7d0-8c880b91fb26)

AxiomEmbedded brings domain-aware engineering skills, specialist agents, lifecycle workflows, platform knowledge and validation tools into one reusable engineering environment. It helps teams work across the product lifecycle—from requirements and architecture to implementation, verification, validation and maintenance—while keeping project context and engineering evidence connected.

The platform is designed to work with different AI coding agents and local engineering toolchains. It supports both new development and existing-project (brownfield) work.

## At a glance

| Capability | Current repository inventory |
|---|---:|
| Engineering skills | **292** |
| Specialist agents | **35** |
| Domains | **15** |
| Platforms | **27** |
| MCP tools | **43** |
| AI client integrations | **10** |

The skill catalogue contains 230 `axiom-*` skills and 62 legacy-compatible entries. Skill maturity is tracked individually: 69 production, 4 beta and 219 experimental entries in the current registry. Maturity describes the state of the skill package; it is not a certification or compliance claim.

## What AxiomEmbedded provides

- **Domain-aware engineering:** reusable knowledge and workflows for automotive, aerospace, defense, industrial, robotics and other embedded domains.
- **Lifecycle coverage:** requirements, architecture, implementation, coding, review, safety, security, verification, validation, debugging and maintenance.
- **Platform awareness:** MCU, MPU, SoC, MPSoC, FPGA and other compute targets, with bare-metal, RTOS and embedded Linux environments.
- **Agent interoperability:** use supported AI clients through their native configuration and the Axiom MCP interface.
- **Engineering context:** connect project profiles, skills, rules, tools, artifacts and traceability information.
- **Validation and evidence:** run deterministic checks and retain generated run manifests and reports for review.

## How it fits together

```mermaid
flowchart TB
    U[Engineers and AI agents]
    C[Agent clients<br/>OpenCode · Copilot · Claude · Codex · others]
    I[Axiom interfaces<br/>CLI · MCP · optional HTTP transport]
    E[Context and workflow engine]
    K[Skills · specialist agents · rules · templates]
    D[Domain and platform profiles]
    T[Engineering tools and automation]
    A[Project artifacts and evidence]

    U --> C --> I --> E
    K --> E
    D --> E
    E <--> T
    E --> A
    A --> E
```

The project artifact graph is intended to be the engineering source of truth. AI responses, reports and documents are outputs or evidence; a chat transcript should not replace the project's controlled requirements, design records or test results.

## Engineering coverage

| Area | Examples |
|---|---|
| Domains | Generic embedded, automotive, aerospace, space, defense, industrial, robotics, medical, energy, rail, marine, telecom, IoT, consumer and semiconductor |
| Compute | MCU, MPU, SoC, MPSoC, FPGA, GPU, NPU and DSP |
| Execution | Bare-metal, FreeRTOS, Zephyr, NuttX, AUTOSAR OS, embedded Linux and mixed systems |
| Languages | C, C++, Rust, Python and assembly |
| Lifecycle | Requirements, architecture, implementation, integration, verification, validation, release and maintenance |
| Intelligent engineering | Edge AI, TinyML, model optimisation, deployment and inference validation |

Domain-specific activities remain separate where their process, assurance objectives or evidence differ. Shared engineering capabilities can be reused, while domain and standard applicability is selected through project context.

## Get started

### Install

Recommended:

```bash
uv tool install axiom-embedded
axiom doctor
axiom engage --domain automotive --platform mcu
axiom mcp --check
```

Alternative installation with pipx:

```bash
pipx install axiom-embedded
```

For development from a source checkout:

```bash
git clone https://github.com/PRATIK082/AxiomEmbedded.git
cd AxiomEmbedded
pip install -e ".[test]"
python -m axiom_cli doctor --skip-tests
python -m axiom_cli engage --domain automotive --platform mcu
```

See the [installation guide](docs/ecosystem/install.md) for optional transports and air-gapped installation.

## Connect your AI client

AxiomEmbedded supports 10 client integrations. Install the configuration for the client you use:

| Client | Command |
|---|---|
| OpenCode | `axiom install --client opencode` |
| Claude Code | `axiom install --client claude` |
| Codex | `axiom install --client codex` |
| Gemini CLI | `axiom install --client gemini` |
| GitHub Copilot | `axiom install --client copilot` |
| Cursor | `axiom install --client cursor` |
| Cline | `axiom install --client cline` |
| Aider | `axiom install --client aider` |
| Kilo Code | `axiom install --client kilo` |
| OpenHands | `axiom install --client openhands` |

You can scope an installation to selected domains or skill groups:

```bash
axiom install --client opencode --domains automotive,robotics
axiom install --client opencode --groups diagnostics,safety-security
```

See [AI client compatibility](integrations/clients/MCP_CLIENTS.md) and the [OpenCode guide](integrations/clients/OPENCODE.md).

## Explore the skill framework

Skills are maintained in one catalogue and organised into rule-based groups. Groups are views over the catalogue, not duplicate folder trees.

### Install individual skills with the skills CLI

AxiomEmbedded skills use the portable `SKILL.md` format and can be installed into supported AI coding agents directly from this repository:

```bash
# Browse and select skills interactively
npx skills add PRATIK082/AxiomEmbedded

# Install one skill by its folder/skill name
npx skills add PRATIK082/AxiomEmbedded --skill axiom-autosar-classic-architecture
```

This installs the selected skill package; it is separate from installing the full AxiomEmbedded CLI and MCP runtime described above.


```bash
axiom skills list
axiom skills search "requirements analysis"
axiom engage --group diagnostics --domain automotive
axiom skills run axiom-diagnostics-uds --objective "Review the diagnostic design"
```

When contributing or changing a skill, update the source skill and catalogue, then regenerate and validate the derived indexes and client files:

```bash
python -m axiom_cli skills apply
python -m axiom_cli skills apply --check
```

Start with the [Skill Framework](docs/SKILL_FRAMEWORK.md), [Authoring Guide](docs/skills/AUTHORING_GUIDE.md) and [Skill Groups](docs/skills/GROUPS.md).

## Development and quality checks

The CI workflow checks Python compilation, repository consistency, the skill pipeline, the test suite and the Axiom doctor command.

Run the main checks locally before submitting a change:

```bash
python -m compileall -q axiom_cli packages scripts
python -m axiom_cli repo validate
python scripts/skill_pipeline.py --check
python -m pytest -q
python -m axiom_cli doctor --skip-tests
```

New skills and capabilities should include machine-readable metadata, clear inputs and outputs, domain applicability, links to related skills, and deterministic tests or evaluation cases where practical. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Project documentation

- [Documentation home](docs/index.md)
- [Installation](docs/ecosystem/install.md)
- [Skill framework](docs/SKILL_FRAMEWORK.md)
- [Skill authoring](docs/skills/AUTHORING_GUIDE.md)
- [Skill groups](docs/skills/GROUPS.md)
- [OpenCode integration](integrations/clients/OPENCODE.md)
- [Roadmap](docs/ROADMAP.md)
- [Pending features and launch checklist](docs/PENDING_FEATURES.md)
- [Security policy](SECURITY.md)
- [Contributing](CONTRIBUTING.md)

## Safety and assurance boundary

AxiomEmbedded provides engineering workflows, automation and reference checks. A passing tool or skill check is not proof of functional safety, cybersecurity, airworthiness, regulatory compliance or certification. The adopting project must establish its applicable standards and editions, assurance objectives, independence requirements and evidence with qualified personnel and authorised tools.

Do not upload confidential customer material, credentials or proprietary standards text. The repository contains project-authored guidance and standards metadata; it does not redistribute proprietary normative standards content.

## License

AxiomEmbedded is licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for additional notices.
