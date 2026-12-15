# Retrieval inspector

Edit `inspector.tsx`, not the generated `src/cortex/api/static/js/inspector.js`.
From this directory with Node 22 and Chrome installed, run:

```sh
npm ci
npm test
```

The test builds first, then opens the actual chat page in headless Chrome.
Playwright intercepts all requests and supplies a delayed SSE response.
No server, model credentials or stored user data are needed. To type-check
and bundle only, run `npm run build`. Commit the resulting ES module with
source changes. The two declaration files describe the shared JS helpers.

To follow the data, start with `openEvidence` in the chat module. The adapter
renders the selected message into one React root. Sources normalizes fusion
scores within the answer. Trace sums timed steps and skips escalation markers
when positioning bars. The shell owns the scrim and emits the close event.
