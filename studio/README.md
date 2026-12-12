# Medskill Panda Studio: Claude Code, Codex or a model on your computer

## Interface language

The page opens in Vietnamese; **VI | EN** at the top right switches to English and is remembered in
the browser. All interface text lives in `web/i18n.js` (Vietnamese source → English); text built by
`app.js` goes through `t()`. `tests/test_platforms.py` fails if a Vietnamese string has no English
entry. This does not change the language of slides or papers (that is chosen in the before-start window for slides, or follows the request).

## Models on your own computer

Choose **LLM trên máy / Local model** under **AI for Panda Agent** on Setup & connection. Studio still runs Claude Code with the
plugin, hooks and the browser permission bridge, but sets `ANTHROPIC_BASE_URL` to a server on this
computer and points every model slot (main, background, subagents) at the model you pick
(`local_llm.py`). Supported servers, all with an Anthropic-compatible `POST /v1/messages`:

| Server | Default address |
|--------|-----------------|
| Ollama 0.14+ | `http://127.0.0.1:11434` |
| LM Studio 0.4.1+ | `http://127.0.0.1:1234` |
| llama.cpp `llama-server` | `http://127.0.0.1:8080` |
| Custom (vLLM, LiteLLM proxy…) | your URL |

**Load list** reads `/v1/models` (or Ollama's `/api/tags`). Studio connects only to loopback
addresses unless `PANDA_LOCAL_LLM_ALLOW_REMOTE=1`; these requests bypass HTTP proxies. The child
process gets a placeholder key (`PANDA_LOCAL_LLM_TOKEN` overrides it) and every Anthropic, Bedrock,
Vertex or OAuth credential variable is removed, so your real sign-in is never sent to the local
server; non-essential traffic to Anthropic is turned off. *Continue in Terminal* copies a command
with the same variables.

Limits: local models are much weaker at long tool-using work, so expect stops and wrong numbers and
read the plan and audit closely; Claude's hosted web search is unavailable; use a context of 64k
tokens or more. Checked with the real Claude Code CLI against a stand-in server, not with a real
local model.

## One-click connection and model choice

**Setup & connection** (or **Connect** at the top right) runs the checks itself: `claude --version`,
`claude auth status`, `codex --version`, `codex login status`, and a model-list request to the local
server. Each is a fixed command; nothing typed in the browser reaches a command line. **Sign in**
starts `claude auth login` or `codex login`, which open the provider's sign-in page in your browser;
Studio shows that link too and never sees a password or token. The login process stops after ten
minutes if it is not finished.

The model box (Setup & connection, **AI for Panda Agent**) follows the engine. Claude Code: your default, the aliases `fable`, `opus`, `sonnet`,
`haiku` (the latest model of each line), or a full name such as `claude-opus-5-5`. Codex: free text
with suggestions read from your own `~/.codex/config.toml` and the CLI's model cache; empty keeps
your Codex default. The choice is passed as `--model` / `-m`, validated on the server.

The **Bamboo** page opens on **Suggestions**: pick the kind of talk and what the slide has to say,
and it shows three layouts with the reason for each (the same rules as
`skills/presentation-bamboo/scripts/bamboo_suggest.py`). The other tabs list the 60 slide types by
job, the 108 talk skeletons, the posters and the styles. **Use in the Agent** carries the layout and
style to the Agent, where they show as a line above the prompt box until the session starts; the layout
chip opens a window with previews of every layout, filterable by text, talk type and job and
recoloured in the chosen style.

**Next step.** When a turn ends without open questions, buttons under Panda's answer suggest the next
job: for a talk, check numbers and citations, shorten slides, make a poster, or change the language,
format or style; for a manuscript, a submission check, an abstract or slides; otherwise the next step
of the plan. A button only fills the prompt box. *Change language, format or style* reopens the
before-start window and writes the new choices into the request, because Studio's settings reach the
agent on the first turn of a session only.

## Codex

In addition to the original Claude bridge described below, choose **OpenAI Codex (ChatGPT)** under **AI for Panda Agent** on Setup & connection after installing the official Codex CLI and signing in (`codex login`, `codex --version`). The full universal archive is required: the Codex adapter reads packaged portable workflows under `openai/plugin/skills`. It does not install a marketplace automatically, store API keys, or call an independent API. The model follows your Codex configuration unless you pick one in Studio. The first run binds the project session to the selected provider. To change engine, use a new project or explicitly reset the displayed conversation/session; project files remain. Reconfirm consent for the selected AI provider each run.

Codex runs `codex --ask-for-approval never exec --json --sandbox workspace-write --skip-git-repo-check -c sandbox_workspace_write.network_access=false` with the prompt on stdin, resuming a validated UUID only for the same provider. This denies escalation, not a bypass of the sandbox. It is not an exact equivalent of the Claude browser permission bridge; shell network is disabled and required dependencies or research tools may be blocked. Use a native interactive Terminal session for permission-dependent work. Author approval gates are instructions on Codex/OpenAI, not Claude hooks. Review the actual plan, evidence, audit and generated files. Local data may be processed by the selected remote model; never upload unauthorized or identifying patient data.

The one-click check reports `codex login status`; it does not test a full run. Tests use synthetic CLI output only. See https://learn.chatgpt.com/docs/non-interactive-mode . The native ChatGPT plugin has its own separate package.

---

# Medskill Panda Studio

## Quick start (macOS recommended)

macOS and Linux can skip steps 1 and 3: `curl -fsSL https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.sh | sh` installs into `~/medskill-panda` (or updates it), adds a "Medskill Panda Studio" app (macOS `~/Applications`, Linux applications menu) and starts Studio. Files fetched by curl are not quarantined, so Gatekeeper does not ask. Projects stay in `~/Medskill Panda Projects`. Windows: `powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.ps1 | iex"` does the same with `install.ps1` (Start menu and desktop shortcuts to `Start Medskill Panda.bat`). Both run `studio/install_pdf.py`, which installs PyMuPDF into the user site of that Python (`MEDSKILL_PANDA_NO_PDF=1` skips it); Setup's **Install now** runs the same script. Both installers then run `studio/install_cli.py`, which installs Claude Code with Anthropic's own installer when neither Claude Code nor Codex is found (`MEDSKILL_PANDA_NO_CLAUDE=1` skips it). Studio opens on a welcome page (author, five steps, connection check); its **Install** buttons run the official Claude Code or Codex installer (`/api/install-cli`) and **Sign in** starts `claude auth login` / `codex login`, then the page rechecks until signed in and moves on to the overview. Setup's **Update** (`studio/updater.py`) compares the version on GitHub main, then runs `git pull --ff-only` in a clone or downloads the archive, copies it over this folder and restarts Studio on the same port and token. On Windows the running `Start Medskill Panda.bat` is left as it is until the install command runs again.

1. Extract the entire plugin ZIP, including hidden `.claude-plugin/`. Do not run from inside the ZIP.
2. Install Python 3.9+ and Claude Code from https://code.claude.com/docs/en/quickstart . Sign in with `claude auth login` in Terminal, then check `claude --version`. An eligible Claude account or configured API access is required; use may incur charges. A separate Studio key is not required.
3. Double-click `Start Medskill Panda.command` (if macOS says it cannot verify the file, click Done, then System Settings → Privacy & Security → Open Anyway, or run `xattr -dr com.apple.quarantine <folder>` once; or use Terminal instead). In Terminal: `cd /path/to/medskill-panda` then `python3 -B studio/server.py`. The server prints a loopback URL and opens the default browser. Linux: `sh start-studio.sh`. Windows: use `Start Medskill Panda.bat` or `py -3 -B studio/server.py`; the original plugin has POSIX hooks and some tasks may need WSL/Git Bash. Python 3.9+ required; Windows launchers have not been tested on Windows.
4. Create a project. Pick a workflow, add permitted/de-identified source files, select your preferred output and enter a prompt. Confirm the data-processing checkbox and send.
5. Respond to the agent's questions. Approve each content gate separately. Inspect the full tool request before allowing one call. Deny if unsure. Permission requests expire after 110 seconds. A tool permission is not author approval of a plan, data, or poster manifest.
6. Download project files via the interface. Use the local folder for large files (>100 MB). Keep the Terminal running while using Studio; Ctrl+C stops the server and terminates the active Claude process.

## What works without Claude

Browse all installed skill descriptions and Bamboo scenarios/styles, prepare prompts, create local projects, and add permitted source files. Actual AI execution requires Claude Code. The status checks the presence of the CLI, not authentication. No model responses are simulated in normal operation.

## Workflow

- `Panda Agent` is a native Claude Code agent definition in `agents/panda.md`; Studio appends the same instructions to the CLI system prompt, and loads the complete plugin with `--plugin-dir`. It sends one real print-mode turn at a time, parses JSONL output, and resumes its Claude session ID. It displays actual assistant text, tool names, and results on disk.
- For a new project turn, the selected skill, language, output format, source filenames and Bamboo preference are passed to Claude. Later turns send your typed reply as-is to preserve author confirmations. To change the job, create a new project or state the change explicitly; the settings in the right panel apply to the first turn. "Phiên mới" resets the Studio transcript and session reference, not Claude's stored session or local files.
- Medical presentations retain all original brief, plan, evidence, render and audit gates. Posters retain exact author-approved manifest/asset requirements. Bamboo is design guidance, not an alternative evidence source. No fabricated data or clinical images.
- **Tool permissions** (Setup & connection, Claude Code only) sets `--permission-mode` on every turn:
  *Ask every time* → `default` (each request goes through the browser bridge below), *Allow creating
  and editing files in the project* → `acceptEdits`, *Allow everything, never ask* →
  `bypassPermissions`. The welcome page asks for it at first start. The choice is saved by the server in
  `_studio/settings.json` next to the projects (so it survives a change of browser), validated, and also
  used by *Continue in Terminal*; a request without a mode uses the saved one. Plugin hooks (plan gate, slide checks) run in every mode. An organisation
  policy that disables bypass mode makes the run fail with Claude Code's own message.
- Agent uses a small stdio MCP tool configured just for the active run (`--permission-prompt-tool`) to show unresolved tool requests in the browser. It only returns an explicit one-time user decision; errors/timeouts/stop deny. Existing Claude settings, hooks and organization policies remain authoritative; pre-authorized tool calls may not prompt. No permission bypass flags are used. User questions should be ordinary chat messages, not `AskUserQuestion`, which is disabled in print mode. Some tools/connectors require Claude's native interaction and cannot be approved through the bridge. Use "Tiếp tục trong Terminal" to copy a command for resuming the current session; do not run the same session in both clients simultaneously. Close the terminal session before resuming in Studio; messages from Terminal are not mirrored into the Studio transcript, but Claude can retain its own session context.
- Claude Code's CLI/permission-tool contracts can change. Update Claude Code if a supported flag is rejected; refer to https://code.claude.com/docs/en/cli-reference and https://code.claude.com/docs/en/headless . If the local permission bridge is blocked or unsupported, use native interactive Claude Code. No browser tool can override managed policies. The Studio does not install skill dependencies automatically; the original skill requirements still apply (Node/PptxGenJS, uv/Python packages, LaTeX, etc.).

- **Live progress.** While a run is going, the bar above the chat shows the current step and a
  percentage, the elapsed time, what the agent is doing now ("Writing crs-talk/build/deck.json ·
  6.9 KB", "Running: Build the deck") and the stage list with ✓ done, ● in progress, ! waiting for
  you. The percentage comes from the talk folder's `STATUS.md` (one row per stage, each weighted by
  how long that stage usually takes, and `doing 14/22` while a stage works through a list);
  without one, from the agent's own to-do list; without either, only the steps and the clock are
  shown. The bar also estimates the time left for the current step and for the whole run: from
  the step's own pace once it has a count, otherwise from its typical length, with later steps
  scaled by how fast this run has been. No estimate is shown while Panda waits for you. Claude
  Code runs with `--include-partial-messages`, so a long file shows up while it is still being
  written. After 45 s without news the bar says the model is still working. The bar sits above the
  chat; there is no separate activity log. `studio/progress.py` does the bookkeeping; it shows file names and command
  descriptions, never file contents.
- **PDF tools.** Setup & connection shows whether PyMuPDF is installed in the Python running Studio
  (it crops the figures and tables of source PDFs onto slides); **Install now** runs
  `studio/install_pdf.py`, and **Copy command** gives the same pip line.
- **Helper tools.** The same page lists the programs some skills need (`studio/install_tools.py`):
  Python packages (python-pptx, python-docx, pypdf, openpyxl, requests, markitdown, matplotlib,
  pillow), Node.js, pptxgenjs, LibreOffice, Pandoc, LaTeX, Tesseract OCR and Git. Each install command is fixed in
  the `TOOLS` table; the page only names the tool (`POST /api/install-tool`). Studio runs it when no
  administrator password is needed: winget on Windows, Homebrew on macOS, `pip --user`, and
  `npm install --prefix ~/Medskill Panda Projects/_studio/tools` for pptxgenjs. Otherwise (apt on
  Linux, BasicTeX on macOS) it shows the command to copy and the download page. Programs installed
  while Studio runs are often not on its PATH yet: Studio also looks in the installers' folders and
  adds them, and `NODE_PATH` for pptxgenjs, to the agent's environment. Anything else a skill needs
  is proposed by the agent and goes through the tool permission prompt.
- **Questions in a pop-up.** When Panda needs a decision (brief questions, plan approval, a choice
  between options) it ends its message with a fenced `panda-questions` JSON block (the format is in
  `studio/asking.py`, added to the agent's instructions for Claude Code and Codex). When the run ends,
  Studio opens a form: options with the recommended one marked, an "Other…" field, "Accept all
  recommendations", and "Send answers", which sends one message (`Q1 (label): answer`). The block is
  hidden from the chat; "Answer the questions" under the message reopens the form. Numbered
  "Q1 … / Recommended: …" questions without a block are picked up too.

## Files and privacy

The server binds only to `127.0.0.1`, chooses a random free port, validates Host, uses per-launch UI and per-run bridge tokens, and provides no public endpoints or shell-command API. Do not expose it through a reverse proxy, tunnel or public network. Local tokens are not a sandbox against other same-user processes; Claude Code still has its configured file and tool permissions. Review the source, trust only your own plugin and project files, and do not allow unsafe commands. The server does not install packages or run arbitrary command strings supplied by the browser. It launches the installed CLI with argument arrays. `PANDA_CLAUDE_BIN` is an optional executable override set in the local environment (not exposed in the UI); use only a trusted CLI executable.

Default workspace: `~/Medskill Panda Projects/` (`PANDA_STUDIO_HOME` can override). `projects/<id>/sources/` stores uploaded files; other output paths are determined by the selected skill. `_studio/<id>.json` contains the local transcript and Claude session reference. The Results panel lists only finished files: PowerPoint, Word, PDF, Excel and HTML files in an `out/`, `outputs/` or `deliverables/` folder when there are any, otherwise those outside the working folders (`build/`, `audit/`, `evidence/`, `figures/`, `sources/`…); **Open folder** opens the project folder for everything else. The Projects page renames, opens the folder of and deletes projects: a deleted project (its record and its folder) moves to `_studio/trash/<id>/` and can be restored; **Delete for good** and **Empty trash** remove it from disk. A project with an active run cannot be deleted. Claude Code also keeps its own session logs. The Studio lists only supported file types in each project, skips hidden and symlinked paths, and offers attachment downloads. Uploads: permitted extensions, 25 MB per file. Download cap: 100 MB per file. Nothing is automatically published to GitHub. Studio does not store API credentials. Its local file storage does not imply that model processing is local: Claude may transmit source contents to Anthropic or authorized connectors per your account and permission choices. Use authorized, de-identified inputs; clinical content is for professional review.

## Troubleshooting

- CLI not detected: check `claude --version`, add its directory to PATH, restart Studio. The launcher includes standard macOS paths.
- Sign-in error: sign in using the native terminal, then retry. Check `claude doctor`.
- Permission bridge not found/unsupported: update Claude Code, or resume via native Terminal. The run will surface errors instead of claiming success.
- Dependencies: see the selected skill's SKILL.md. A successful agent reply is not necessarily a final artifact: inspect actual files and required approvals/audits.
- Local port: `python3 -B studio/server.py --port 8765`; avoid exposing it publicly.

## Verification status

The local web interface, request validation, local file handling, CLI stream parsing and permission bridge can be exercised using the included test harness with an explicitly simulated CLI. Real authenticated Claude Code runs depend on the user's installation, plan, OS and policies. One signed-in Claude Code run on Linux (project, Bamboo suggestions, a tool permission allowed in the browser) has been checked; Codex runs and the Windows and macOS launchers have not. Use the native Terminal fallback if a CLI contract differs. The original plugin's external dependencies and clinical outputs are not certified by this UI test.
