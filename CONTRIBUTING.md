# Contributing to Awesome OpenCode CLI Subagents

Thank you for your interest in contributing to this collection!

## 🤝 How to Contribute

### Adding a New Subagent

1. **Choose the right category** - Place your subagent in the most appropriate category folder
2. **Test your subagent** - Ensure it works with OpenCode V2
3. **Update required files** - When adding a new agent, you must update:
   - **Main README.md**: Add your agent to the appropriate category section
   - **Category README.md**: Add detailed description
   - **Your agent .md file**: Create the actual agent definition following the template
4. **Submit a PR** - Include a clear description of the subagent's purpose

### Agent Template Format

All agents must follow this YAML frontmatter structure:

```markdown
---
description: When and why this agent should be invoked
mode: subagent
permissions:
  - action: edit
    resource: "*"
    effect: allow
  - action: shell
    resource: "*"
    effect: allow
steps: 20
---
```

### Permissions and Model Independence

Use native V2 `permissions` rules with `action`, `resource`, and `effect`.
The last matching rule wins; put broad rules before exceptions. Choose permissions
for the task rather than copying the example's editing and shell access blindly.
An `edit: deny` rule does not block writes performed through an allowed shell.

Do not mix V1 fields (`tools`, `permission`, `temperature`) into V2 frontmatter.
Keep profiles independent of provider and model. Configure sampling on a compatible
model variant in the user's configuration; agent `request.body` is currently
retained but not sent to the model.

### Step Guidelines

Choose a step limit based on the agent's task:

| Task Type | Steps | Examples |
|-----------|-------|----------|
| Code Generation | 20 | backend-developer, python-pro |
| Debugging | 25 | debugger, error-detective |
| Code Review | 25 | code-reviewer, security-auditor |
| Infrastructure | 20 | devops-engineer, terraform-engineer |
| Architecture | 25 | api-designer, microservices-architect |
| Documentation | 15 | documentation-engineer |
| Research | 20 | market-researcher, trend-analyst |
| Strategy/Product | 20 | product-manager, business-analyst |
| Creative | 20 | ui-designer, content-marketer |

### Validation

With Python 3 and PyYAML available, run:

```bash
python scripts/validate-agents.py
```

This checks YAML and permission structure, not runtime enforcement. Test the agent
in OpenCode V2 as well. See the [migration guide](docs/migration-v2.md) for regression
checks and the historical sampling values.

### Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-subagent`)
3. Add your subagent following the template
4. Submit a pull request with a clear description

## 📝 License

By contributing, you agree that your contributions will be licensed under the MIT License.
