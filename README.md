# ai-skills

Reusable, language-agnostic [Claude](https://claude.ai) skills for software engineering teams. They help Claude make, record and review architecture decisions, both while **generating code** and while **reviewing existing code**.

The repository is a Claude Code **plugin marketplace**. Each plugin under `plugins/` is a group of related skills.

## Plugins and skills

### `software-architecture`

| Skill | What it does | Added |
|---|---|---|
| [`architecture-characteristics`](plugins/software-architecture/skills/architecture-characteristics/SKILL.md) | Turns requirements into a short, measurable list of architecture characteristics ("-ilities"), picks the top 3, scopes them per deployable unit, and defines fitness functions. Also reviews whether a codebase supports the characteristics it needs. | since v0.1.0 |
| [`component-design`](plugins/software-architecture/skills/component-design/SKILL.md) | Identifies top-level components: domain vs technical partitioning, discovery with actor/actions, workflow or event storming, granularity, the entity trap, and when one deployable is enough. | since v0.3.0 |
| [`architecture-style-selection`](plugins/software-architecture/skills/architecture-style-selection/SKILL.md) | Chooses, justifies and reviews an architecture style (layered, modular monolith, pipeline, microkernel, service-based, event-driven, space-based, SOA, microservices, hybrids): monolith vs distributed, data placement, sync vs async. One reference file per style, a ratings matrix and a ranking script. | since v0.4.0 |
| [`architecture-decision-records`](plugins/software-architecture/skills/architecture-decision-records/SKILL.md) | Writes, supersedes, reviews and finds ADRs: what is architecturally significant, the three decision anti-patterns, a template with compliance, approval rules, and a script to create, supersede, index and lint ADRs. | since v0.5.0 |
| [`modularity-review`](plugins/software-architecture/skills/modularity-review/SKILL.md) | Reviews how code is split into modules: cohesion, coupling metrics, connascence, cycles and complexity. Includes a language-agnostic dependency-graph script (JS/TS, Python, Java/Kotlin, C#, Go) that can run in CI. | since v0.2.0 |
| [`architecture-risk-assessment`](plugins/software-architecture/skills/architecture-risk-assessment/SKILL.md) | Rates and tracks architecture risk with an impact × likelihood matrix, risk assessments by area and criterion with trend, and collaborative risk storming. Includes a script for assessments and for consolidating participants' ratings. | since v0.6.0 |
| [`architecture-diagrams`](plugins/software-architecture/skills/architecture-diagrams/SKILL.md) | Draws and reviews architecture diagrams as code (Mermaid, C4-PlantUML, Structurizr): C4 context, container and component views, workflows, deployment and quanta, with clear conventions, plus guidance on presenting architecture. | since v0.7.0 |

## How the skills work together

Each skill can be used alone, but they follow the order in which architecture decisions are usually made, and they share files in each project's repository so the output of one becomes the input of the next:

```
requirements ─► architecture-characteristics ─► component-design ─► architecture-style-selection
                     │                                │                       │
                     ▼                                ▼                       ▼
docs/architecture/characteristics.md   docs/architecture/components.md   ADR + style rules
                                                                              │
             architecture-decision-records  ◄────────── every significant decision
             architecture-diagrams          ◄────────── views of the result
             architecture-risk-assessment   ◄────────── before committing, and periodically
             modularity-review              ◄────────── keeps the code matching the design
```

```
docs/architecture/
  characteristics.md      ← architecture-characteristics
  components.md           ← component-design
  decisions/              ← architecture-decision-records (style choice, mitigations, standards)
  diagrams/               ← architecture-diagrams
  risks.csv               ← architecture-risk-assessment
```

When Claude writes or changes code in a repo that has these files, the skills make it read them first: it respects the top characteristics, the style's rules and the accepted ADRs, and doesn't add structure (queues, caches, service splits) nobody asked for. Review modes are read-only unless you ask for changes.

Four skills include small, dependency-free Python scripts you can also run yourself or in CI:

| Script | Does |
|---|---|
| `modularity-review/scripts/module_graph.py` | Module dependency graph, coupling metrics, cycles, forbidden-edge rules (JS/TS, Python, Java/Kotlin, C#, Go) |
| `architecture-style-selection/scripts/rank_styles.py` | Ranks architecture styles against your top characteristics |
| `architecture-decision-records/scripts/adr.py` | Create, supersede, index and lint ADRs |
| `architecture-risk-assessment/scripts/risk.py` | Risk assessment grid with trends, and risk storming consolidation |

## Install

### Option 1: Claude Code plugin (recommended for teams)

In a terminal:

```bash
claude plugin marketplace add aminerhanemi/ai-skills
claude plugin install software-architecture@aminerhanemi-ai-skills
```

Or inside a Claude Code session:

```
/plugin marketplace add aminerhanemi/ai-skills
/plugin install software-architecture@aminerhanemi-ai-skills
```

Check it loaded:

```bash
claude plugin list
claude plugin details software-architecture
```

If you have no GitHub SSH key, set `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1` in your environment first, so Claude Code clones over HTTPS.

Get updates later (each release bumps the plugin `version`):

```bash
claude plugin update software-architecture@aminerhanemi-ai-skills
```

or, inside a session, `/plugin marketplace update aminerhanemi-ai-skills`. You can also turn on auto-update for the marketplace under **Marketplaces** in `/plugin`.

**Share it with everyone working on a project.** Run this once in the project's folder and commit the `.claude/settings.json` it writes:

```bash
claude plugin marketplace add aminerhanemi/ai-skills --scope project
```

Teammates who trust the folder then get the marketplace registered automatically and can install the plugin from it.

### Option 2: Copy a single skill into Claude Code

Without the plugin system, copy a skill folder into one of these:

- `~/.claude/skills/` (just you, in every project)
- `<project>/.claude/skills/` (everyone working on that project; commit it)

```bash
git clone https://github.com/aminerhanemi/ai-skills.git
cp -r ai-skills/plugins/software-architecture/skills/architecture-characteristics ~/.claude/skills/
```

### Option 3: Claude app (web, desktop)

1. Zip the skill folder, so that the zip holds the `architecture-characteristics/` folder with `SKILL.md` inside:
   ```bash
   cd ai-skills/plugins/software-architecture/skills
   zip -r architecture-characteristics.zip architecture-characteristics
   ```
2. In Claude, open the skills settings and upload the zip. Skills must be enabled for your account or organization.

## Using the skills

Skills load automatically when your request matches their description; you don't need to name them. In Claude Code, plugin skills can also be called directly, for example `/software-architecture:architecture-characteristics`.

Example prompts:

- *"Here are the requirements for our new booking system. Identify the architecture characteristics and write `docs/architecture/characteristics.md`."*
- *"Review this repository: does the architecture support the characteristics in `docs/architecture/characteristics.md`? List the gaps by risk."*
- *"Propose fitness functions for our top 3 characteristics, using the tools that fit this stack."*
- *"Add an order export feature."* (in a repo with a characteristics file, Claude checks it before choosing a design)

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## Repository layout

```
.claude-plugin/marketplace.json           marketplace catalog
plugins/
  software-architecture/
    .claude-plugin/plugin.json            plugin manifest
    skills/
      architecture-characteristics/
        SKILL.md                          instructions Claude follows
        references/                       loaded only when needed
        templates/                        output templates
```

## Contributing

1. Add or change a skill under `plugins/<plugin>/skills/<skill-name>/`. Keep `SKILL.md` procedural and short; move detail to `references/`.
2. Keep skills language-agnostic. Give examples in more than one language where code is shown.
3. Bump `version` in the plugin's `plugin.json` so installed copies pick up the change.
4. If you have Claude Code, validate before pushing:
   ```bash
   claude plugin validate .
   ```

## Credits

The architecture skills are inspired by the ideas in *Fundamentals of Software Architecture: An Engineering Approach* by Mark Richards and Neal Ford (O'Reilly, 2020). The skills are written independently in our own words and contain no text from the book; read the book for the full reasoning and examples. This project is not affiliated with the authors or the publisher.

## License

[MIT](LICENSE)
