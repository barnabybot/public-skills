# Automatic Conversation Titles

cmux generates short workspace titles from conversations unless a manual title is set.

## Configuration

Back up `~/.config/cmux/cmux.json`, then set inside its `automation` object:

```json
"workspaceAutoNaming": true,
"autoNamingAgent": "claude"
```

Validate, reload and verify (`enabled: true` and `summarizer_agent` match):

```bash
cmux config check && cmux reload-config
cmux rpc workspace.set_auto_title '{"probe":true}'
```

Allow the 180-second cooldown between title attempts. On Codex sessions, inspect
`~/.cmuxterm/codex-hook-sessions.json` (`autoNameLastTitle`) and restore the
backup plus `cmux reload-config` to roll back.
