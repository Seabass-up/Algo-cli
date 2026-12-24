# Changelog

All notable changes to Algo CLI are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and release tags use the package version prefixed with `v`.

## [Unreleased]

### Security

- Update wcmatch to 13 for CVE-2026-141598, where a long path matched against a
  file-search glob with several `**` could stall a search. Python 3.11.0 to
  3.11.4 stay supported through wcmatch 13.0.

### Fixed

- Read owner catalogs larger than 2 MB. The former fixed limit made catalog
  reads and reference searches fail once a catalog grew past it. The remaining
  16 MB bound only guards against damaged files.
- Seven intelligence library modules that the CLI does not call at runtime:
  `occ_editor` keeps line endings, `log2_histogram` percentiles stop at the
  largest observation, `gatherer` ranks by time in the queue, `prefetch` keeps
  requested paths that are already cached, `kernel_plugins` reports union types,
  `boundary_compaction` pairs each result with one call, and
  `research_workspace` refuses different content under one ID.

## [0.20.5] - 2026-12-16

### Added

- Task-sized context budgets and model-advertised thinking levels for
  DeepSeek V4.1 Flash cloud tags, including `deepseek-v4.1-flash:1214-cloud`.
  Use `/thinking efforts` to see available levels. Jev workload hints are
  advisory and do not change permissions.
- Explicit operator opt-in for cloud image analysis via
  `/vision --allow-cloud --model MODEL IMAGE`. Model-initiated vision stays local.

### Fixed

- Reject interrupted Ollama streams and incomplete tool batches. A text-only
  length cutoff can resume once if the continuation matches the prior text.
- Keep shell commands discoverable when allowed and show catalog tools on
  relevant tasks. Preserve existing action approvals and tool restrictions.
- Keep reference metadata private by default across decision routing, cached
  results and fallback. Protect generated catalogs against unintended edits.
- Include runtime hardening, managed-browser and dependency fixes since 0.20.4.

## [0.20.4] - 2026-11-10

A patch release of repairs found by a whole-codebase review, plus bounded
runtime diagnostics. See `docs/henry-release-0.20.4.md` for scope and gates.

### Added

- Bounded public/runtime metadata diagnostics (`runtime_diagnostics`, exact
  read-only `/selfcheck` and `/context` forms) and native MLX decision-model
  compatibility checks. Diagnostics report the live session configuration and
  say "unavailable" rather than false or zero when it is missing.

### Fixed

- `edit_file` and `batch_edit` keep CRLF line endings and refuse non-UTF-8
  files unchanged instead of rewriting them with replacement characters.
- No-test commands (`cargo test --no-run`, `go test -n`, `make -n`,
  `-DskipTests`, `gradle -x test`) no longer count as test verification, and
  goal mode no longer completes from text the completion gate withheld.
- A local model server that never becomes ready is not respawned on every
  prompt, and the status footer no longer starts it.
- The harness index no longer rebuilds on every load when a source file is one
  the build excludes; retrieved context keeps record summaries.
- Plain questions are no longer routed as code changes by substring matches.
- `/ship commit --files` from a repository subdirectory acts on the
  workspace-root path it validated, instead of failing or staging another file.
- Smaller repairs in model metadata caching, explicit `/ctx`, tool argument
  errors, git evidence, provider stream errors, Google Docs text, deep links,
  browser egress, reasoning search and library modules.
- Reject malformed compaction summaries and retain a model-visible warning when
  conversation history has been compressed with a lossy fallback.
- Make partial text reads explicit and resumable, including long lines, within
  the actual tool-message limit. Align managed-worktree exclusions across search
  backends while retaining ordinary hidden source files.

## [0.20.3] - 2026-10-16

### 0.20.3 Core CLI Candidate

- Prepare the Continuum-only runtime, bounded Jev coordinator and interrupted
  stream/cancellation reliability repairs for exact-source qualification.
- Require deterministic evidence for exact calculations; preserve decision
  uncertainty, shell approvals and independent workspace verification. Add
  machine-keyed graph/probability and confident-wrong-answer regressions.
- Align protected draft capture with the fresh 0.20.3 candidate; do not reuse
  the immutable 0.20.2 tag or its draft evidence.
- Include Go 1.26.9 and qualified website dependency repairs. Keep signed native
  features disabled and the public catalog free of owner data.
- Publication remains conditional on local and hosted core-release gates;
  see `docs/henry-release-0.20.3.md` for scope and excluded native features.

## [0.20.2] - 2026-09-25

A patch release. It closes a secret-redaction gap in captured session command
output, refreshes the managed-browser security pin, and carries the
runtime-reliability and terminal-theme work merged since 0.20.1.

### Security

- Strip terminal control sequences from captured `session_command` output
  before redaction. With `FORCE_COLOR` set, a color code directly before
  `access_token=` defeated the secret pattern's word boundary, and a `/google`
  error reached the model with the token unredacted; 0.20.1 is affected. The
  secret and Bearer patterns no longer depend on a leading word boundary.

### Fixed

- `jev_kernel_status` had no reachable grant in any mode; it is now a local
  runtime read in the baseline set. `jev_question_contract` stays
  approval-gated.
- `jev_question_contract` in its default `lint` mode resolved to the provider
  target and was denied as a setup gap that no approval could resolve. Local
  lint now resolves to a runtime target with baseline access; `review`, `run`
  and `followup` keep provider scope, data-egress capability and session
  approval.
- `/agent team` options are parsed with quote awareness: `--roles="planner, critic"`
  is accepted, and `--roles` inside quoted task text stays part of the task
  instead of selecting specialists or being removed.
- A team specialist that was already inside its locked status write when the run
  was cancelled can no longer move its thread back to `running` or finish it as
  another status: the thread store refuses in-progress writes over a terminal
  status, and a cancelled thread can only be finished as cancelled.
- Missing-grant denials name the action, target and missing scope, say whether
  the denial is policy or a setup gap, and give the recovery step.
- An identical denied call is not retried within the turn and gets no second
  approval prompt; three identical blocks stop the run.
- `action_search` indexes slash-command capabilities such as
  `/google gmail-list`, maps email, mail and inbox to Gmail, and reports
  "no match" instead of "unavailable". `available_actions(topic)` matches the
  same way.
- Harness stats and the index-quality recommendation explain why the last
  embedding pass did not run.
- Rich cannot resolve compound styles such as `bold primary`, so about thirty
  surfaces (logo, banner, error label, thinking text, headings) rendered
  unstyled and several footer chips failed contrast. Every style is now a
  named token with contrast floors, and `/reload` no longer leaves the footer
  on the previous theme.

### Changed

- One color profile (truecolor, 256, 16 or mono) is detected once from
  `COLORTERM`, `TERM`, `NO_COLOR`, `FORCE_COLOR` and the Windows console and
  applied to output, prompt and footer together. 16-color terminals keep
  success, warning, error and info distinct; `NO_COLOR` and `TERM=dumb` use
  bold, dim and reverse only; `FORCE_COLOR` raises the detected depth.
- Assistant Markdown and code blocks follow the active theme instead of Rich's
  defaults. All seven themes, including `redeye`, are documented.
- Jev tool text states that Jev returns advisory judgments only and names the
  routes that can browse, read mail or act.
- Refresh the Boron managed-browser pin to Chrome `154.0.8037.57` with its
  package checksum, release timestamp, regenerated dpkg lock and coupled
  fixtures, keeping the 72-hour security-update limit.
- The predecessor upgrade smoke baseline moves to public `0.20.1`.

### Release Limits

- M8 retains five blocked external-browser metrics and M9 retains thirteen
  blocked requirements. No external-browser or model-quality qualification is
  claimed from local deterministic evidence.

## [0.20.1] - 2026-09-23

A patch release from a whole-codebase bug hunt. Candidate issues were
confirmed by reading or running the code, independently challenged, and fixed
with a regression test each.

### Fixed

- Tool-call and tool-result lines no longer parse tool arguments or output as
  Rich markup. Text such as `ls [/tmp]` used to crash the turn and leave an
  unanswered tool call in history, and code previews silently dropped
  bracketed text (`d[key]` showed as `d`). Recalled-context and info lines
  get the same treatment.
- Tool failures reported as `Error reading/writing/listing ...` are now
  classified as failures instead of "worked".
- `search_files` keeps ripgrep matches when ripgrep also reports errors (for
  example one unreadable folder) and marks the result as partial. Long
  stderr no longer stops the search early. The Python fallback now honors
  path globs such as `**/*.py`, `dir/*.py` and `!*.md`, case-insensitively on
  Windows.
- `run_shell` keeps leading whitespace on the first output line, so formats
  such as `git status --short` stay intact.
- A schemeless `OLLAMA_HOST` (for example `127.0.0.1:11434`) no longer fails
  the readiness check and blocks every prompt, and the supplemental gateway
  receives a normalized host.
- Agent-block models are routed to Ollama Cloud or local Ollama by the block's
  own model instead of the active model.
- `--oneshot --json` always ends with a `done` event, reporting `partial` when
  saving the configuration fails.
- `/agent` fixes: a model error marks the block as failed; tasks that begin
  with `show`, `switch`, `resume` or `fork` are only treated as thread
  commands when followed by a thread reference; apostrophes and quotes in the
  task no longer drop `--pipeline` or `--roles`; Ctrl+C on a team run stops
  waiting for running specialists.
- Saving a memory never overwrites a `memory.json` that exists but cannot be
  read safely; an empty file still counts as no memories. One invalid legacy
  fact no longer breaks `/remember` or turns off recall, and the load error
  clears after a successful repair.
- Lessons written as paragraphs (the template format) are indexed, not only
  `## ` sections.
- Automatic memory capture rejects complaints and reported speech such as
  "You always forget to run the tests".
- When the context summarizer fails, the lossy fallback summary is reported
  instead of being used silently.
- Code-RAG re-embeds chunks after an embedding-width or embedder change
  instead of failing on every turn, keeps older indexes usable after upgrade,
  and drops deleted files from the repository map.
- A source file with a future modification time no longer forces a full
  harness re-index on every load.
- Ctrl+C during a streamed answer keeps the partial answer in the
  conversation and says so.
- `/agent resume` and `/agent fork` no longer treat English words made of hex
  letters (`add`, `beef`, `decade`) as thread references; a reference followed
  by a task must contain a digit or match a full thread id.
- A schemeless `OLLAMA_HOST` now also works for embedding identity and the
  gateway upstream, so code, lesson and memory retrieval stay semantic.
- File contents that happen to begin like a tool error are no longer recorded
  as failed tool calls, in the chat loop, `/agent`, one-shot and program runs.
- Partial search results are recorded as not fully successful.
- Malformed search globs such as `*[^]` no longer crash the Python fallback.
- `/agent team` cancellation stops `write_file` before it writes and
  terminates a running `run_shell` command.
- Ctrl+C during a parallel tool batch returns within a bounded wait and keeps
  every tool call paired with a result.
- `/diff`, `/changes`, agent-block panels, `/help`, the memory table and the
  runtime overview show bracketed text literally instead of treating it as
  Rich markup.
- Existing lesson indexes are rebuilt with the new chunker, and lesson text
  containing comment markers is kept intact.
- Memory capture: `needed`/`embedded` standing rules are accepted, and
  first-person complaints (`I always forget ...`) are rejected.
- Files created after the last code-RAG scan are found on the next scan.
- The settled thinking panel shows both the opening and the ending of long
  reasoning, and the live panel keeps indentation.

### Changed

- Ctrl+C at the prompt clears a half-typed line; on an empty line it asks for
  a second Ctrl+C (or Ctrl+D) before exiting.
- The footer reflects `/safe`, `/auto`, `/theme` and `/cd` changes
  immediately.
- The model-wait spinner shows the elapsed time, and switches to "loading" for
  slow local model loads.
- The live thinking panel follows the newest reasoning instead of freezing
  after the first 1,200 characters.
- Errors show their class and, for connection, timeout and missing-model
  failures, a short hint about what to check.

### Security

- The public-release scan also rejects local keychain item names used for
  companion credentials, in source and in built artifacts.

### Release Limits

- Native signing, M8 external-browser metrics and other blocked hardening
  work remain blocked and are not claimed.

## [0.20.0] - 2026-09-20

### Added

- Add explicit, session-only `/mode yolo` activation with an owner, process,
  and workspace binding. YOLO is never saved, inherited by child agents, or
  enabled by a prompt, copied configuration, or harness refresh.
- Route memory through native Continuum when it is explicitly selected, with
  fail-closed scoped context, revision-bound writes, and no fallback backend.
  `algo-cli config memory repair` removes retired memory selectors from an
  existing configuration while preserving every other setting.
- Add the optional Jev kernel: `jev_question_contract` sends bounded,
  advisory question contracts to the separately installed `jev-workflows`
  companion. Lint runs locally; inference requires `algo-cli config jev enable`
  and session approval, and validated answers never authorize actions.
- Keep the normal model, context, tool, reflection, and safety status visible
  during generation and tool execution on supported interactive terminals.

### Changed

- Let user-activated YOLO preapprove registered in-scope actions while retaining
  safe-mode denials, credential and direct-send restrictions, protected memory
  boundaries, target checks, child isolation, and post-mutation verification.
- Allow curated owner-bound read-only observation outside the active workspace
  in YOLO without extending cross-workspace mutation authority.
- Normalize an empty typed-program output list to the final step and ignore only
  redundant active-workspace `cwd` fields owned by the runtime. Conflicting
  workspaces and invalid plans remain rejected.
- Remove the ordinary tool-round and verification-recovery ceilings while YOLO
  is active; saved `/toolmax` behavior is unchanged after leaving YOLO.
- Preserve live YOLO activation through `/reload` without persisting it, and use
  native cloud-model context limits instead of stale catalog stamps.
- Show a short `/` menu of common commands, group `/help` by category, and
  reveal subcommands after their parent command. Existing command names and
  aliases still work.
- Render the in-progress footer with the same content, colors, and spacing as
  the prompt footer, so submitting a question no longer restyles it.

### Removed

- Ship `docs/ALGO.md` as an empty template instead of a populated pattern
  catalog. Each user keeps their own catalog at `~/.algo_cli/ALGO.md`, which
  Algo indexes in place of the template; `/intelligence init` creates it.
- Remove the Acrobat, finance, and construction kernels and their modules from
  the package. Personal kernels are declared in
  `~/.algo_cli/kernels/kernels.json` and load on that machine only; `/kernel`
  lists them separately from built-in kernels.

### Fixed

- Stop a startup crash when Continuum's required shared context exceeds the
  default packet size: Algo retries once with the backend-reported size, up to
  a hard cap, without dropping required records.
- Check protected-memory Git paths with their exact bytes, so a hard link with a
  non-UTF-8 name cannot bypass the link check, and never launch a
  `continuum-memory` command found inside the current repository.
- Stream Continuum replies under a fixed size limit, keep `/memory help`
  available when the backend is down, and bound the personal kernel file.
- Keep a context window set with `/ctx` even when it equals a common model
  default; only unrecorded automatic values are promoted to the native window.
- Refresh the Boron managed-browser pin to Chrome `153.0.8010.52` with its
  Debian package checksum, release timestamp, regenerated dpkg lock, and
  coupled fixtures, so hosted browser qualification is within the 72-hour
  security-update limit.
- Distinguish compiler-format failures from missing runtime authority so valid
  YOLO programs are not reported as approval failures.
- Classify slash-command inspection by each handler's real argument contract.
  Mutating `/host`, `/model`, `/system`, `/goal`, `/google`, and related forms
  no longer inherit read-only output capture or inspection treatment.
- Preserve `/memories` output capture and keep mutating command output on the
  normal non-captured policy path.
- Restore terminal scroll margins on normal completion, resize, suspension,
  termination, and hangup; suppress terminal controls for JSON output and
  terminals without VT support.
- Accept both current owned Swift test-bundle identities without weakening path
  or process-ancestry checks, and update the dependency lock past known `anyio`
  advisories.
- Pin release upgrade qualification to the actual published `0.19.2`
  predecessor and its exact public wheel bytes instead of the obsolete
  `0.18.0` baseline, including the real published updater for pipless
  `uv-pip` installations instead of a manual bootstrap bypass.

### Release Limits

- Retired memory backends (Echo Veil and D-57) are removed, not supported as
  options or fallbacks. Their historical records are left unchanged.
- M8 retains five blocked external-browser metrics and M9 retains thirteen
  blocked requirements. This release does not claim external-browser or model-
  quality qualification from local deterministic evidence.

## [0.19.2] - 2026-09-13

### Fixed

- Detect standalone `uv pip` installations from distribution metadata and
  update them through `uv pip --python` instead of assuming their virtual
  environment contains the `pip` module, while preserving `uv tool` ownership
  for custom configured tool directories.
- Allow the post-upload PyPI verifier up to six observations with 30 seconds of
  scheduled backoff for absent or partially visible matching files. Malformed
  responses and conflicting files still stop publication immediately.
- Report an empty successful PyPI response and a missing SHA-256 field as
  explicit validation failures. Only HTTP 404 represents an absent version.
- Correct release documentation to distinguish the published package from
  later development changes.
- Refresh the Boron managed-browser package, checksum, release observation, and
  coupled test fixtures for Chrome `153.0.8010.36`, including the generated
  Debian package lock used by hosted Linux builds.
- Bind protected draft capture to the exact `v0.19.2` tag while deriving
  GitHub's assigned release ID from one unambiguous, bounded release listing.
  Preserve the immutable tagged source separately from the current protected-main
  publisher so exact-asset recovery remains possible after `main` advances.

## [0.19.1.post1] - 2026-09-10

This post-release removes the unpublished Echo Veil Git reference
from public package metadata while retaining the exact development and
qualification pin. It also carries the release-verifier and scheduler-safe test
corrections and empty browser-proxy cancellation accounting qualified after the
original immutable candidate was tagged. It is published on PyPI and as an
[immutable GitHub release](https://github.com/Seabass-up/Algo-cli/releases/tag/v0.19.1.post1).
The changes documented under 0.19.1 below are included in this release.

## [0.19.1] - Unpublished Candidate

This candidate was superseded by the published `0.19.1.post1` package. Its
immutable tag is retained unchanged because its direct Git dependency made its
package metadata incompatible with PyPI. The earlier unpublished 0.19.0 tag and
draft are also retained unchanged and must not be published.

### Fixed

- Stop browser event processing at the first terminal navigation result even
  when Chrome coalesces later events into the same pipe read. Preserve verified,
  failed, handoff, and unknown outcomes and mandatory browser cleanup; do not
  retry a rejected session or treat failure as success.
- Discover Astra through the signed-in Codex model catalog and preserve provider
  routing and reasoning settings instead of hiding newer models behind a stale
  fallback list.
- Recover from eligible empty/partial Responses streams with bounded retries,
  retain partial output, and preserve denial, cancellation, and uncertain-effect
  barriers instead of repeating unsafe work.
- Repair Echo credential-registry/startup compatibility and protected retrieval;
  bind descendant reads to authorized roots and reject link, reparse, rename,
  and stale-evidence races without a plaintext-memory fallback.
- Preserve saved workspace settings during transient smoke and one-shot runs.
- Reuse static Windows security API bindings while keeping identity, ownership,
  ACL, and path authorization checks fresh; preserve explicit CRLF/LF bytes.
- Bound verification recovery when a permitted verifier is unavailable. Denied
  tools and model narration cannot establish task completion.
- Clarify unchanged updates: the command installs compatible published packages,
  not unpublished GitHub commits, and does not claim the latest version when
  installed metadata cannot be verified.
- Stop Windows launchers before unsafe self-replacement and print an exact,
  quoted PowerShell command for the owning package manager. Published 0.18.0
  needs this external upgrade path; retrying its active launcher cannot fix
  WinError 32.
- Handle bare `algo-cli update` before legacy migration or app-state reads so
  recovery does not depend on broken or unqualified application state. Keep
  normal and one-shot startup migration checks intact, and print recovery
  commands without inserting line breaks into paths.

### Release Operations

- Bind live browser evidence to the builder's complete package provenance:
  exact Debian snapshots, package-lock digests and counts, and explicit false
  hermetic/reproducible claims. Exercise the real producer-to-consumer contract
  so a stale hand-written fixture cannot hide an incompatible record.
- Preserve the live browser driver's closed failure codes in hosted diagnostics,
  including cleanup failures. Unknown exception text remains redacted, failed
  runs remain blocked, and no passing evidence is written after a rejection.
- Obtain GHCR's exact pull challenge before exchanging the isolated Docker
  login for a Bearer token. Do not send Basic credentials to blob endpoints;
  keep exact realm, service, scope, size, digest, and redirect checks intact.
- Record the owner's explicit one-release delegation for 0.19.0 environment
  approvals. Delegated approval is not independent human review and cannot
  bypass failed checks or authorize later releases.
- Correct browser-build evidence validation for pinned Buildx/BuildKit output:
  accept finite provenance resource samples, bind the uploaded source archive
  and nested frontend request, and resolve image-config identity from the
  digest-verified platform manifest. Report closed, content-free build failure
  codes without exposing raw logs or weakening publication and approval gates.
- Qualify real source-bound builds in ordinary CI, including standard Hatchling
  ZIP metadata, its automatically included `.gitignore`, and canonical
  dependency-range ordering. Accept the versionless local-project lock entry
  while requiring exact build-tool pins. Reject special-file entries and
  hidden directory payloads, and retain exact source and reproducibility receipts.
- Freeze the stability candidate separately from the unfinished contained test
  runner. No new model-callable contained execution or native browser/computer
  control is enabled by this release.
- Add a digest-pinned published-0.18.0 upgrade check alongside clean wheel
  installation on Linux, Windows, and macOS. Exercise pip, uv, and both pipx
  backends with synthetic user-state preservation and repeated-update checks.
  On Windows, exercise the external owning-manager path and verify the new
  launcher's refusal separately; do not claim the old self-updater works.
  Explicitly close synthetic SQLite connections and require temporary-state
  cleanup before recording a passing result.
- Adopt the owner's explicit single-owner release policy: only Seabass-up may
  trigger and approve releases, with self-review and administrator bypass of
  the environment approval wait allowed. Existing protected-source,
  immutability, browser-evidence, and package-provenance gates remain mandatory.

### Changed

- Bound the governed memory bridge to Echo Veil's scope-aware 0.8 API, added a
  full-commit-pinned optional extra, and canonicalized Algo's credential-free
  `localhost` Ollama default to an IP-literal loopback before Echo validation.
- Replaced the duplicate in-memory Echo wrapper with one authoritative bridge
  to `echo_veil.agent_memory`, enforced matching supported source/distribution
  versions plus pinned non-editable installation identity, and separated
  installation, crypto, write, index, retrieval, persistence, restart,
  rotation, and health readiness facts.
- Routed ordinary remember, automatic capture, context recall, listing, and
  deletion through Echo when protection is required; curated/history mutations
  are explicitly prohibited instead of creating a plaintext shadow.

### Security

- Rejected the incompatible Echo Veil 0.5 API instead of reporting it as
  supported, and replaced raw initialization exception classes in optional-mode
  warnings with bounded operational failure codes.
- Added fail-closed required protection, non-leaking diagnostics, scoped profile
  configuration without raw key material, and a fresh-process black-box test
  proving ordinary write → confidential disk state → restart → authorized
  recall while rejecting a mismatched scope.
- Redacted the process working directory from one-shot session events and made
  similarity scoring numerically stable for very large finite vectors so
  runtime warnings cannot disclose local source paths.
- Made automatic memory capture fail closed and opt-in through a versioned
  consent marker; legacy saved booleans can no longer authorize durable writes.
- Added a commit-pin, PEP 610, and installed-RECORD integrity gate for Echo
  Veil, kept registry dependencies under a hashed lock audit, and upgraded
  `cryptography` past `PYSEC-2026-3552`.
- Applied the same hashed registry audit and separate Echo identity audit to
  release builds, and refreshed the website lock to remove all reported npm
  advisories without restoring the quarantined marketing changes.

## [0.18.0] - 2026-07-17

### Added

- ActionSpec tools, commands, providers, and kernels are materialized as retrievable `runtime_capability` records with policy, prerequisites, compatibility, and known limitations.
- The harness retrieval benchmark now includes frozen multilingual, code-switching, translated-alias, multi-hop, cross-source, and temporal-supersession workloads with recall@k, MRR, nDCG, citation precision, and a fixture digest.
- Harness status reports privacy-safe external-store adapter availability, indexed provenance, deterministic conflict policy, and malformed or unavailable extra-root diagnostics.
- Operations guides cover external stores, provider authentication recovery, runtime capability indexing, and the truthful Echo Veil activation contract.

### Changed

- A 10/10 score now requires the versioned multilingual/complex retrieval-quality payload and its metric thresholds in addition to the existing stability and reusable-index performance evidence.
- Superseded knowledge remains explicitly searchable but is excluded from automatic context injection.

### Fixed

- Invalidated ChatGPT/Codex OAuth sessions attempt one bounded refresh and otherwise clear unusable access state with actionable reauthentication guidance.
- Runtime readiness uses exact loopback host parsing and a short synchronized negative cache; timed-out web fetches release only semaphore permits owned by their request.
- Terminal configuration errors suggest the closest valid subcommand instead of falling through or failing ambiguously.

## [0.17.0] - 2026-07-15

### Added

- A terminal-first `algo-cli config` workflow provides redacted provider status, guided setup, authentication, verification, and cleanup without crowding the interactive slash-command palette.
- Google Workspace setup now guides Desktop-app OAuth configuration and launches the PKCE loopback login flow from the normal terminal.

### Changed

- xAI model and X-search access now use the documented `XAI_API_KEY` route; legacy local xAI OAuth state is detected for migration but is no longer used by the runtime.
- ChatGPT/Codex, Google, and xAI setup guidance is consistent across startup diagnostics, provider routing, slash commands, README documentation, and the website install page.

### Security

- OAuth token persistence and refresh are process-serialized to prevent concurrent refresh-token rotation races, and remote credential-bearing endpoint overrides require HTTPS.
- Shell timeouts terminate descendant process groups, timed-out web fetches have a bounded concurrency budget, and X-search cache metadata is normalized against multiline injection.
- Runtime state loading tolerates corrupt or unreadable JSON, rejects invalid environment keys safely, preserves private file modes, and avoids unbounded lock-file growth.

### Fixed

- `algo-cli config setup google` now executes the requested setup instead of falling through into the interactive agent runtime.
- Invalid Google redirect-port settings fall back safely, cache-write failures no longer discard valid X-search results, and OAuth error redaction preserves useful HTTP status codes while removing credentials and callback codes.

## [0.16.0] - 2026-07-14

### Added

- Content-free per-round model telemetry records token counts, timing, context sources, schema cost, and compaction decisions without retaining prompt or completion text.
- A frozen medium-repository evidence-reconciliation benchmark includes a recorded fixture digest, explicit model warmup, keepalive support, and warmup-excluded timing receipts.
- Regression coverage now exercises the optional autonomous-engineering, finance-intelligence, intelligence-helper, and quantization paths.

### Changed

- One-shot requests use a smaller execution contract, tool selection applies specialized intent gates and schema token budgets, and successful verifier output is replaced by immutable compact receipts.
- Typed programs reconcile nested verifier evidence into the outer execution ledger so successful checks remain provable without carrying their full output through later model rounds.
- Quantization uses a NumPy-only symmetric Lloyd-Max implementation and corrected TurboQuant-IP transform, residual, payload, and matrix-shape handling.

### Fixed

- Optional finance modules consistently normalize decimal and date boundaries, and optional intelligence helpers now handle structural identifiers, plugin paths, search state, process sequences, and generated React imports correctly.
- Autonomous-engineering sessions now preserve SQLite identifiers and artifacts, tolerate empty batches, use stable timing statistics, and avoid unsupported macOS subprocess memory limits.
- Google OAuth callback state is isolated per run, and optional integrations fail cleanly when their dependencies are unavailable.

## [0.15.1] - 2026-07-13

### Changed

- Typed action programs now clamp timeout-aware nested actions to the remaining wall-clock budget and accurately document the cooperative limit; semantic supersession preserves read snapshots across intervening mutation epochs.

### Added

- `algo-cli update` upgrades the published distribution through pipx, uv tool, or the current Python environment's pip without initializing or changing user runtime state.

## [0.15.0] - 2026-07-13

### Added

- OAuth-backed Codex model discovery for GPT-5.6 Sol, Terra, and Luna, plus independent per-model reasoning effort controls through `/thinking effort`.
- Deferred BM25 action discovery and a bounded typed program runtime with runtime-owned capability ceilings, canonical per-action approvals, content-addressed intermediate artifacts, and immutable hash-chained mutation receipts.
- A repeated context-efficiency release benchmark covering schema conversion/recall, selected-schema tokens, typed-program intermediate-result compression, and semantic supersession.
- Query-aware structural repository maps with weighted personalized CodeRank, token-budgeted symbol outlines, and score provenance in code-RAG results.
- A deterministic baseline-versus-structural retrieval benchmark with ambiguous central-module cases and semantic-specificity guardrails.
- Worktree-backed durable agent threads with `/worktree`, `/agent switch`, repository/branch/HEAD validation, collision-safe repository-hashed paths, and isolated forks by default.
- A structured `/ship` workflow for fingerprinted and scoped commit, freshly checked push, and idempotent draft pull-request creation.
- Active `worktree-isolation` and `pre-push-gate` kernel contracts with explicit approval and safety metadata.

### Changed

- Ordinary turns now expose a bounded task-relevant tool catalog instead of all schemas; request budgeting includes the visible schema cost, and older successful resource snapshots are replaced with compact provenance receipts while mutation and verification evidence stays protected.
- Code RAG now fuses embedding similarity with structural importance while retaining a semantic-only baseline mode; project-graph construction reuses the consent-filtered file inventory instead of walking the repository twice.
- Agent-thread records now persist bounded workspace and Git-digest evidence while omitting absolute paths from model handoffs.
- Direct `/model NAME` selection now reconciles the provider route instead of inheriting stale Ollama Cloud state; dashboards label xAI and ChatGPT routes correctly.
- The runtime overview now advertises only controls the prompt loop actually implements.

### Security

- One-shot `approval-mode=never` now derives denials from the central Action Registry rather than a stale hard-coded mutation list.
- Structured publishing blocks stale plans, protected branches, path escapes, oversized or secret-bearing security inputs, Git object overlays, unresolved LFS payloads, mismatched upstreams, and remote divergence. Bounded disk-backed scans cover every outgoing commit's raw metadata, paths, and delta; immutable object-ID refspecs and destination binding prevent prefix-truncation, metadata-secret, remote-default, and remote-rewrite bypasses.
- Repository-provided release scripts are never executed implicitly by `/ship`; the public-release scanner remains an explicit CI/release gate and normal user-configured Git hooks retain standard Git semantics.
- Worktree removal refuses ignored files as well as tracked and untracked changes, derives its removal boundary independently of editable records, and validates live Git identity. Resume, switch, and isolated fork require the exact recorded HEAD plus working-state digests; dirty state must stay in the same worktree or continue in a new worktree/thread after commit.
- Raw Git mutation classification now handles bounded global options and fails closed for aliases or unknown subcommands instead of allowing `git -C`, `git -c`, or configured-alias bypasses.

### Fixed

- GPT-5.6 subscription requests now use the Codex Responses Lite contract, preserve `max` effort, surface reasoning-summary deltas, and avoid forwarding unsupported Ollama output-limit fields. Short or previously persisted `sol`, `terra`, `luna`, and `lunna` names are canonicalized before provider routing instead of falling through to Ollama.
- NDJSON tool events now report non-zero shell exits as failures.
- Resumed threads no longer lose their restored workspace to heuristic project resolution.

## [0.14.0] - 2026-07-11

### Added

- Persistent runtime-agent threads with `/agent resume`, `/agent fork`, and bounded handoff context.
- `/agent team` fan-out for two to four read-only specialists followed by a single write-owning integration pipeline.
- Kernel listing, contract inspection, and runtime wiring checks.
- A ten-gate harness scorecard, offline retrieval benchmark, competitive evidence contract, and production-path algorithm-effectiveness probes.
- Bounded, privacy-gated automatic memory capture with timestamps, fingerprints, deduplication, and `/memory-auto` controls.
- Runtime execution guardrails, Git-evidence capture, performance telemetry, and explicit verification contracts.
- `python -m algo_cli`, a side-effect-free `doctor`, public release scans, isolated-wheel smoke tests, and trusted-publishing workflows.

### Changed

- Renamed the public package, command, configuration directory, and environment variables to Algo CLI. The `ollama-cli`, `~/.ollama_cli`, and `OLLAMA_CLI_*` forms remain temporary migration aliases.
- Packaged the curated algorithm, memory, wiki, and skill corpus inside the wheel so an installed harness has the same built-in knowledge as a source checkout.
- Made external agent stores and index-compute-lab explicit opt-ins. Changing either setting rebuilds the index without disabled records.
- Moved SciPy and TurboVec to the optional `quantization` extra and PDF rendering to the `pdf` extra.
- Single-sourced the version from `algo_cli.__version__` and updated package, command, documentation, and release metadata to `0.14.0`.
- Published the PyPI distribution as `algo-cli-runtime` because `algocli` already occupies the conflicting namespace; the product and installed command remain `algo-cli`.
- Reduced repeated prompt construction, context scans, vector work, and cache churn on hot runtime paths.
- Restricted experimental plugin status checks to manifest inspection; loading a plugin no longer claims unsupported dynamic registration.

### Security

- Removed personal profiles, business-specific integrations, machine paths, generated inventories, and private project examples from the public tree and distributions.
- Added metadata-only connector/MCP indexing, credential redaction, source and artifact privacy scans, and a separate full-history privacy gate.
- Kept local external context out of model requests until the user explicitly enables the corresponding source.
- Kept the unauthenticated Go harness gateway loopback-only unless remote binding is explicitly allowed.

### Fixed

- Failed or cancelled first-run model selection no longer marks onboarding complete.
- `algo-cli --version` and `algo-cli doctor` no longer build an index, scaffold identity files, or otherwise mutate a fresh home.
- Installed wheels now retain the reviewed algorithm catalog and all required curated product-memory categories.
- Harness readiness now reports optional or unavailable subsystems accurately instead of inflating the score.
- Unknown slash commands are rejected instead of falling through to the model.
- Runtime agent commands, slash-command ownership, kernel actions, memory paths, and retrieval algorithms are covered by the release test suite.
