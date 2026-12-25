# Research Agent Skills

Research agent skills for all academic work, from catching fake citations to reviewing literature and writing research
grants and papers. The library has 250 skills for Claude Code, Codex, Cursor and other AI agents that read the open
[Agent Skills](https://agentskills.io) format.

This package is the Python installer. It needs Python 3.11 or newer and does not need Node.js.

## Install a skill

```bash
uvx research-agent-skills install citation-verification
```

Or install the command first:

```bash
pip install research-agent-skills
research-agent-skills --help
```

Skills that were renamed or merged in 2.0 still install under their old names: the installer uses the successor and prints a
notice. Seven skills were removed without a successor, and installing one of them shows the reason.

## Links

- [Browse all skills](https://skills.kalarislabs.com)
- [Source code and demo](https://github.com/KalarisLabs/research-agent-skills)
- [Documentation](https://docs.kalarislabs.com/research-agent-skills)
- [2.0.0 release notes and migration table](https://github.com/KalarisLabs/research-agent-skills/blob/v2.0.0/RELEASE_NOTES/v2.0.0.md)
- [Report a vulnerability](https://github.com/KalarisLabs/research-agent-skills/blob/main/SECURITY.md)

## License

[MIT](https://github.com/KalarisLabs/research-agent-skills/blob/main/LICENSE), copyright 2026 Kalaris Labs. Some skills are adapted from third-party projects, credited in
[THIRD_PARTY_NOTICES.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/THIRD_PARTY_NOTICES.md).
