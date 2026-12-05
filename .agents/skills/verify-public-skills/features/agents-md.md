# AGENTS.md

Check root instruction files and symlink parity:

```bash
test -s AGENTS.md && test -s home/global.md
wc -c AGENTS.md home/global.md
python3 scripts/check_public_hygiene.py --repo .
```

Source: [AGENTS.md](../../../../AGENTS.md) and [global steering](../../../../home/global.md).
