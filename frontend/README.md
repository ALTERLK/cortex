# Retrieval inspector

Edit `inspector.tsx`, not the generated `src/cortex/api/static/js/inspector.js`.
From this directory with Node 22 and Chrome installed, run:

```sh
npm ci
npm test
```

The tests build first, then open the chat page and the standalone lab in headless Chrome.
Playwright intercepts all requests and supplies a delayed SSE response.
No server, model credentials or stored user data are needed. To type-check
and bundle only, run `npm run build`. Commit the resulting ES module with
source changes. The two declaration files describe the shared JS helpers.

To follow the data, start with `openEvidence` in the chat module. The adapter
renders the selected message into one React root. Sources normalizes fusion
scores within the answer. Trace sums timed steps and skips escalation markers
when positioning bars. The shell owns the scrim and emits the close event.

## Retrieval lab

Edit the HTML, CSS and JavaScript in `lab/`. From the repository root run
`python scripts/build_retrieval_lab.py` to refresh `src/cortex/api/static/lab.html`.
The build requires only the standard library and the v2 reports. Run
`python scripts/build_retrieval_lab.py --offline lab-preview.html` to embed the
font files and their licenses for a standalone preview.

The chat and evaluation sidebars open the lab at `/static/lab.html`. Use
`/` to browse questions, and the left and right arrows to switch stages.
The URL fragment stores the question ID and stage. The page makes no model
requests and never reads a user's documents or conversation.
