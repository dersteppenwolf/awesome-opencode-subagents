# OpenCode V2 migration

## Scope

This checkout distributes 175 agents with native V2 frontmatter. Their Markdown
instructions, descriptions, modes, step limits, and explicit permission effects
are preserved. No provider or model is imposed.

The migration changes the catalogue, not copies already installed in
`~/.config/opencode/agents/` or `.opencode/agents/`. It does not change global
configuration, credentials, plugins, MCP servers, or the remote download source.
Native V2 frontmatter should not be used with OpenCode V1.

## Permission conversion

Legacy `tools` and `permission` maps are replaced by an ordered `permissions`
list. Each rule has `action`, `resource`, and `effect`:

```yaml
permissions:
  - action: edit
    resource: "*"
    effect: deny
  - action: shell
    resource: "*"
    effect: allow
```

The last matching rule wins. The conversion maps tool `true` to `allow` and
`false` to `deny`, renames `bash` to `shell`, and consolidates equivalent `write`
and `edit` settings into `edit`. Actions absent from the original profile remain
absent; no blanket deny rule or additional restriction is introduced.

The original catalogue contained seven tool patterns and two permission patterns:

| Original pattern | Profiles | V2 explicit effects |
| --- | ---: | --- |
| write/edit enabled, bash enabled | 94 | edit allow; shell allow |
| write/edit disabled, bash enabled | 3 | edit deny; shell allow |
| write/edit disabled, bash disabled | 2 | edit deny; shell deny |
| write/edit enabled, bash disabled, webfetch enabled | 11 | edit allow; shell deny; webfetch allow |
| write/edit enabled, bash enabled, webfetch enabled | 2 | edit allow; shell allow; webfetch allow |
| write/edit disabled, bash disabled, webfetch enabled | 8 | edit deny; shell deny; webfetch allow |
| write/edit enabled, bash disabled | 8 | edit allow; shell deny |
| permission edit deny | 32 | edit deny |
| permission edit allow | 15 | edit allow |

**Security limits:** denying `edit` does not block writes through an allowed
shell. This migration preserves that existing limit rather than silently
changing the agents' authority.

V2 allows access outside the project by default, whereas V1 asked first. To
restore that prompt, add the following rule to your own configuration after
reviewing its effect; the migration does not add it globally or to the profiles:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "permissions": [
    { "action": "external_directory", "resource": "*", "effect": "ask" }
  ]
}
```

## Sampling and model independence

Legacy `temperature` fields were removed from 130 profiles. Their 11 distinct
values are recorded below as historical intent, not active V2 settings.

Agent `request.body` is currently preserved but not sent to the model. Do not
move temperature there. To apply sampling settings, choose a model that supports
them, configure a model variant, and reference it with `provider/model#variant`.
That provider-specific configuration is an optional follow-up, not part of this
catalogue migration. Equal sampling values do not guarantee equal model output.

Do not mix V1 fields (`tools`, `permission`, `temperature`) into an agent file
that uses V2 fields such as `permissions`: V2 reads each agent frontmatter as
one format and ignores legacy fields in a V2 file.

## Installation and existing copies

- Manually copy selected files from this checkout to your global or project
  `agents/` directory, or select **Local files** in `install-agents.sh`.
- Back up an installed file before replacing it. The installer installs missing
  agents and removes deselected agents; it does not refresh an already installed
  agent simply because its source changed.
- The installer still downloads remote files from
  `ankitmundada/awesome-opencode-subagents`, branch `main`. Local changes do not
  update that source. The standalone installer has the same limitation.
- A public, unauthenticated check on 2026-12-07 of the configured remote
  `categories/01-core-development/backend-developer.md` URL returned HTTP 404.
  Remote installation is therefore not validated for this delivery; use the
  local checkout. No remote URL was changed.
- `debug.json` is retained unchanged as a legacy diagnostic snapshot. There are
  no references to it in the repository's installation flow, and its filename
  is not an automatically loaded OpenCode configuration filename. If you use it
  manually elsewhere, assess that separate usage before migrating it.

## Validation

Requirements: Python 3 and PyYAML (`python -m pip install PyYAML` if needed).
From the repository root:

```bash
python scripts/validate-agents.py
```

For a regression comparison with the pre-migration Git revision:

```bash
python scripts/validate-agents.py --baseline-ref 036665653583885ddedff7255dec0741ad263c6e
```

The Git comparison uses normalized line endings because Windows checkouts can
differ from Git's stored bytes. To verify exact body bytes and line-ending
preservation against a directory snapshot containing the original `categories/`:

```bash
python scripts/validate-agents.py --baseline-dir /path/to/pre-migration-snapshot
```

The validator checks YAML, duplicate keys, required permission fields and effects,
and absence of legacy fields. With a baseline it also checks paths, metadata,
explicit permission conversion, and the Markdown body. It does not execute tools
or prove runtime enforcement.

### Checks completed on 2026-12-07

- All 175 profiles pass structural validation and regression comparison.
- Exact Markdown body bytes and original CRLF/LF style were verified against
  the pre-migration working-copy snapshot.
- Nine representative permission patterns pass 135 static rule evaluations,
  including inherited allow, ask, and deny effects.
- The validator rejects 12 negative cases, including mixed legacy fields,
  malformed rules, duplicate YAML keys, and conflicting write/edit settings.
- The installer passes Bash syntax validation. Its real local selection and
  installation functions were exercised in a disposable project for all 175
  agents; this is not a full interactive-menu test.
- After the CLI was updated to OpenCode 2.4.5, a private server loaded all 175
  profiles with matching descriptions, modes, step limits, instructions, and
  explicit permission rules. No migration warnings were observed.
- The native permission API passed 36 checks across the nine patterns.
- A local canned OpenAI-compatible model exercised 21 actual tool attempts:
  13 permitted writes, shell commands, and web fetches completed; eight prohibited
  write/shell attempts were excluded from the tool catalogue and forced calls
  failed without performing the prohibited operation.
- The runtime tests used disposable configuration, data, cache, state, database,
  and home directories. No real provider credentials or external model quotas
  were used; both private servers were stopped after testing.
- The migration and tests did not modify global configuration or installed
  agent files. The CLI update was performed separately by the user.

**Coverage limits:** these tests validate profile loading and tool permission
enforcement, not model quality, sampling support, or the user's existing global
plugins/configuration. The model responses were deterministic local fixtures,
and web fetches targeted a local fixture server. Remote installation remains
unvalidated as described above.

## Adoption and reversal

Keep a copy of the existing installed agents until the V2 checks pass. Update
only the agents and destinations you choose; repository migration does not
automatically update installed copies.

The original catalogue is available at Git revision
`036665653583885ddedff7255dec0741ad263c6e`. Review and recover only the selected
files from that revision or your backup when reversing the migration. Do not
reset the whole checkout or discard unrelated changes.

## Official references

- [V1 to V2 migration](https://opencode.ai/docs/migrate-v1)
- [Agent-file format detection](https://opencode.ai/docs/migrate-v1#agent-files)
- [Agents and request settings](https://opencode.ai/docs/agents)
- [Permissions and defaults](https://opencode.ai/docs/permissions)
- [V2 installation](https://opencode.ai/docs/)

## Historical temperature values

These values are documentation only; they are not present in V2 frontmatter.

| Profile | Legacy temperature |
| --- | ---: |
| `categories/01-core-development/api-designer.md` | 0.35 |
| `categories/01-core-development/backend-developer.md` | 0.1 |
| `categories/01-core-development/electron-pro.md` | 0.1 |
| `categories/01-core-development/frontend-developer.md` | 0.1 |
| `categories/01-core-development/fullstack-developer.md` | 0.1 |
| `categories/01-core-development/graphql-architect.md` | 0.35 |
| `categories/01-core-development/microservices-architect.md` | 0.35 |
| `categories/01-core-development/mobile-developer.md` | 0.1 |
| `categories/01-core-development/ui-designer.md` | 0.55 |
| `categories/01-core-development/websocket-engineer.md` | 0.1 |
| `categories/02-language-specialists/angular-architect.md` | 0.1 |
| `categories/02-language-specialists/cpp-pro.md` | 0.1 |
| `categories/02-language-specialists/csharp-developer.md` | 0.1 |
| `categories/02-language-specialists/django-developer.md` | 0.1 |
| `categories/02-language-specialists/dotnet-core-expert.md` | 0.1 |
| `categories/02-language-specialists/dotnet-framework-4.8-expert.md` | 0.1 |
| `categories/02-language-specialists/elixir-expert.md` | 0.1 |
| `categories/02-language-specialists/flutter-expert.md` | 0.1 |
| `categories/02-language-specialists/golang-pro.md` | 0.1 |
| `categories/02-language-specialists/java-architect.md` | 0.1 |
| `categories/02-language-specialists/javascript-pro.md` | 0.1 |
| `categories/02-language-specialists/kotlin-specialist.md` | 0.1 |
| `categories/02-language-specialists/laravel-specialist.md` | 0.1 |
| `categories/02-language-specialists/nextjs-developer.md` | 0.1 |
| `categories/02-language-specialists/php-pro.md` | 0.1 |
| `categories/02-language-specialists/powershell-5.1-expert.md` | 0.1 |
| `categories/02-language-specialists/powershell-7-expert.md` | 0.1 |
| `categories/02-language-specialists/python-pro.md` | 0.1 |
| `categories/02-language-specialists/rails-expert.md` | 0.1 |
| `categories/02-language-specialists/react-specialist.md` | 0.1 |
| `categories/02-language-specialists/rust-engineer.md` | 0.1 |
| `categories/02-language-specialists/spring-boot-engineer.md` | 0.1 |
| `categories/02-language-specialists/sql-pro.md` | 0.1 |
| `categories/02-language-specialists/swift-expert.md` | 0.1 |
| `categories/02-language-specialists/typescript-pro.md` | 0.1 |
| `categories/02-language-specialists/vue-expert.md` | 0.1 |
| `categories/03-infrastructure/azure-infra-engineer.md` | 0.15 |
| `categories/03-infrastructure/cloud-architect.md` | 0.15 |
| `categories/03-infrastructure/database-administrator.md` | 0.15 |
| `categories/03-infrastructure/deployment-engineer.md` | 0.15 |
| `categories/03-infrastructure/devops-engineer.md` | 0.15 |
| `categories/03-infrastructure/devops-incident-responder.md` | 0.3 |
| `categories/03-infrastructure/incident-responder.md` | 0.3 |
| `categories/03-infrastructure/kubernetes-specialist.md` | 0.15 |
| `categories/03-infrastructure/network-engineer.md` | 0.15 |
| `categories/03-infrastructure/platform-engineer.md` | 0.15 |
| `categories/03-infrastructure/security-engineer.md` | 0.15 |
| `categories/03-infrastructure/sre-engineer.md` | 0.15 |
| `categories/03-infrastructure/terraform-engineer.md` | 0.15 |
| `categories/03-infrastructure/windows-infra-admin.md` | 0.15 |
| `categories/04-quality-security/accessibility-tester.md` | 0.15 |
| `categories/04-quality-security/ad-security-reviewer.md` | 0.15 |
| `categories/04-quality-security/architect-reviewer.md` | 0.15 |
| `categories/04-quality-security/chaos-engineer.md` | 0.15 |
| `categories/04-quality-security/code-reviewer.md` | 0.15 |
| `categories/04-quality-security/compliance-auditor.md` | 0.15 |
| `categories/04-quality-security/debugger.md` | 0.05 |
| `categories/04-quality-security/error-detective.md` | 0.05 |
| `categories/04-quality-security/penetration-tester.md` | 0.15 |
| `categories/04-quality-security/performance-engineer.md` | 0.15 |
| `categories/04-quality-security/powershell-security-hardening.md` | 0.15 |
| `categories/04-quality-security/qa-expert.md` | 0.15 |
| `categories/04-quality-security/security-auditor.md` | 0.15 |
| `categories/04-quality-security/test-automator.md` | 0.15 |
| `categories/05-data-ai/ai-engineer.md` | 0.25 |
| `categories/05-data-ai/azure-databricks-platform-architect.md` | 0.15 |
| `categories/05-data-ai/data-analyst.md` | 0.25 |
| `categories/05-data-ai/data-engineer.md` | 0.25 |
| `categories/05-data-ai/data-scientist.md` | 0.25 |
| `categories/05-data-ai/database-optimizer.md` | 0.15 |
| `categories/05-data-ai/llm-architect.md` | 0.25 |
| `categories/05-data-ai/machine-learning-engineer.md` | 0.25 |
| `categories/05-data-ai/ml-engineer.md` | 0.25 |
| `categories/05-data-ai/mlops-engineer.md` | 0.25 |
| `categories/05-data-ai/nlp-engineer.md` | 0.25 |
| `categories/05-data-ai/postgres-pro.md` | 0.15 |
| `categories/05-data-ai/prompt-engineer.md` | 0.25 |
| `categories/06-developer-experience/build-engineer.md` | 0.2 |
| `categories/06-developer-experience/cli-developer.md` | 0.1 |
| `categories/06-developer-experience/dependency-manager.md` | 0.2 |
| `categories/06-developer-experience/documentation-engineer.md` | 0.35 |
| `categories/06-developer-experience/dx-optimizer.md` | 0.2 |
| `categories/06-developer-experience/git-workflow-manager.md` | 0.2 |
| `categories/06-developer-experience/legacy-modernizer.md` | 0.2 |
| `categories/06-developer-experience/mcp-developer.md` | 0.1 |
| `categories/06-developer-experience/powershell-module-architect.md` | 0.35 |
| `categories/06-developer-experience/powershell-ui-architect.md` | 0.35 |
| `categories/06-developer-experience/refactoring-specialist.md` | 0.15 |
| `categories/06-developer-experience/slack-expert.md` | 0.1 |
| `categories/06-developer-experience/tooling-engineer.md` | 0.1 |
| `categories/07-specialized-domains/api-documenter.md` | 0.35 |
| `categories/07-specialized-domains/blockchain-developer.md` | 0.35 |
| `categories/07-specialized-domains/embedded-systems.md` | 0.35 |
| `categories/07-specialized-domains/fintech-engineer.md` | 0.35 |
| `categories/07-specialized-domains/game-developer.md` | 0.35 |
| `categories/07-specialized-domains/iot-engineer.md` | 0.35 |
| `categories/07-specialized-domains/m365-admin.md` | 0.15 |
| `categories/07-specialized-domains/mobile-app-developer.md` | 0.35 |
| `categories/07-specialized-domains/payment-integration.md` | 0.35 |
| `categories/07-specialized-domains/quant-analyst.md` | 0.25 |
| `categories/07-specialized-domains/risk-manager.md` | 0.5 |
| `categories/07-specialized-domains/seo-specialist.md` | 0.55 |
| `categories/08-business-product/business-analyst.md` | 0.5 |
| `categories/08-business-product/content-marketer.md` | 0.5 |
| `categories/08-business-product/customer-success-manager.md` | 0.5 |
| `categories/08-business-product/legal-advisor.md` | 0.5 |
| `categories/08-business-product/product-manager.md` | 0.5 |
| `categories/08-business-product/project-manager.md` | 0.5 |
| `categories/08-business-product/resume-refiner.md` | 0.25 |
| `categories/08-business-product/sales-engineer.md` | 0.5 |
| `categories/08-business-product/scrum-master.md` | 0.5 |
| `categories/08-business-product/technical-writer.md` | 0.35 |
| `categories/08-business-product/ux-researcher.md` | 0.5 |
| `categories/08-business-product/wordpress-master.md` | 0.1 |
| `categories/09-meta-orchestration/agent-installer.md` | 0.1 |
| `categories/09-meta-orchestration/agent-organizer.md` | 0.4 |
| `categories/09-meta-orchestration/context-manager.md` | 0.4 |
| `categories/09-meta-orchestration/error-coordinator.md` | 0.05 |
| `categories/09-meta-orchestration/it-ops-orchestrator.md` | 0.4 |
| `categories/09-meta-orchestration/knowledge-synthesizer.md` | 0.4 |
| `categories/09-meta-orchestration/multi-agent-coordinator.md` | 0.4 |
| `categories/09-meta-orchestration/performance-monitor.md` | 0.3 |
| `categories/09-meta-orchestration/task-distributor.md` | 0.4 |
| `categories/09-meta-orchestration/workflow-orchestrator.md` | 0.4 |
| `categories/10-research-analysis/competitive-analyst.md` | 0.45 |
| `categories/10-research-analysis/data-researcher.md` | 0.45 |
| `categories/10-research-analysis/market-researcher.md` | 0.45 |
| `categories/10-research-analysis/research-analyst.md` | 0.45 |
| `categories/10-research-analysis/search-specialist.md` | 0.45 |
| `categories/10-research-analysis/trend-analyst.md` | 0.45 |
