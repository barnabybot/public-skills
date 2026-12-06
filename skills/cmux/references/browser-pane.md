# Browser Pane Workflow

Keep the terminal on the left and open all browser pages as tabs in one right-hand pane (~50% width).

1. Run `cmux identify --json` (confirm `CMUX_WORKSPACE_ID` matches the caller; the selected sidebar workspace may belong to another task).
2. Inspect `cmux list-panes` and `cmux list-pane-surfaces` to reuse an existing right-hand browser pane.
3. If none exists, focus the terminal pane and split right:

```bash
cmux focus-pane --pane pane:T --workspace workspace:N --window window:W
cmux new-pane --type browser --direction right --workspace workspace:N --window window:W --url 'https://example.com' --focus true
```

4. Open subsequent pages as tabs in that browser pane (`file://` URLs must be absolute with spaces encoded as `%20`):

```bash
cmux new-surface --type browser --pane pane:M --workspace workspace:N --window window:W --url 'file:///abs/path/report%20name.html' --focus true
```

5. Verify layout (`cmux tree --workspace workspace:N --window window:W --json`) and page load:

```bash
cmux browser --surface surface:S wait --load-state complete --timeout-ms 10000
cmux browser --surface surface:S get title && cmux browser --surface surface:S get url
```

If the workspace is hidden, call `cmux select-workspace` when the user asks to view the page.
