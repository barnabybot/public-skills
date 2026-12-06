# Global steering (unified in root AGENTS.md)

Universal steering, repo mapping, tooling discovery (`b <domain> <verb>`),
session continuity, and boundary rules now live together in one unified root
[AGENTS.md](../AGENTS.md) (with `CLAUDE.md` and `GEMINI.md` symlinked to it).

Symlink root `AGENTS.md` directly into every global instruction path your
harnesses read:

```sh
ln -s <your-home-repo>/AGENTS.md ~/.claude/CLAUDE.md
ln -s <your-home-repo>/AGENTS.md ~/.codex/AGENTS.md
ln -s <your-home-repo>/AGENTS.md ~/.gemini/GEMINI.md
```

This file remains as a compatibility pointer for existing links and download
guides. Read [AGENTS.md](../AGENTS.md) for the complete contract.
