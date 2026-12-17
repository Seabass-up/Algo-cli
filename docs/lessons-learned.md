# Lessons Learned



## 2026-12-17: Preserve adapter process outcomes across Python versions

The original CLI-Anything regression expected the Python JSON encoder to
raise on a deeply nested parsed result. The reconciled Python 3.12 run
accepted that result instead, so the envelope omitted the intended
`parsed_result_omitted` marker. Bound parsed adapter results to depth 64 before
serialization. Retain the process status, invocation, output and side-effect
metadata when omitting the parsed value. Keep approval, safe mode and the
Continuum execution boundary in force. A process outcome still does not
verify application state.
The newer main also treats an explicit shell-only declaration as a strict
tool boundary. Keep adapter execution and package management in the separate
`cli-anything` class so shell-only prompts keep their existing surface and
adapter tools remain explicitly selectable. Underlying shell, network and
approval checks still apply to selection and execution.

After PR #98 merged, retain the current main ledger and regenerate Nathan,
M8 and M9 records for the CLI-Anything source and regression corpus. The
focused local checks passed 151 tests on Python 3.12 and 114 adapter and
routing tests on Python 3.10. Those cases cover fixture execution and policy, not live
third-party package changes or external containment.
The refreshed Nathan report passed 17 checks and 31 workloads. M8
recorded nine local passes and five external blockers, with zero local
failures. The M9 audit and hardening gate verified the resulting records.

## 2026-12-17: Reconcile the public QC stack on the current main

The November QC branch conflicted with the newer Go pin, website lock,
and local qualification receipts. On current main, malformed Decider answers
could still escape normalization as an exception or lose their typed error.
Diagnostics treated a successful status call as provider availability even
when its own flags reported a disabled or unprobed provider. The RSC plugin
imported its bundled server copy, so updating the top-level RSC dependency
alone left that import on 19.2.6.

Keep Go 1.26.12 in the module, workflow, and gate assertions. Validate native
answer containers, IDs and objects before normalization, preserving valid
native uncertainty. Preserve explicit false and unprobed availability, and
keep diagnostics free of remote inference. Align React, React DOM, RSC and
the plugin's actual bundled server at 19.3.1 with plugin 0.5.38. Retain
main's independent lock updates and verify the plugin's import in the website
regression. Regenerate M8 and Nathan evidence from the resolved sources,
append its digests, and rebuild the M9 audit without closing external gates.

Local verification: 95 focused Python tests each on 3.10 and 3.12; 23 website
tests plus frozen install, lint, build, and zero npm audit findings; Go race
tests at 70.6% coverage, vet, and no govulncheck findings; nine Rust tests and
85 Swift tests. Native ad-hoc probes do not establish production signing or
hosted browser qualification. The Python 3.10 third-party audit covered all
45 installed external distributions. The unpublished project wheel was
checked separately by the package and installed-source checks. The first M8
attempt also inherited Git config overrides from the desktop shell. The
workspace-verification guard correctly rejected a fixture under those
overrides, including on clean main. Reproduce the CI environment for local
test subprocesses without inheriting Git config overrides; keep the guard.
M8 requalification recorded nine local passes and five external blockers.
Nathan recorded 17 correctness passes and 31 workloads. M9 exact-source
readback and the hardening gate passed with external limitations preserved.

## 2026-12-16: Qualify the actual public predecessor

The source still identified itself as the published 0.20.4, while the
upgrade fixture used 0.20.1. Prepare 0.20.5, bind the draft checks to that
version, and use the downloaded 0.20.4 wheel after comparing its size and
SHA-256 with PyPI and the immutable GitHub asset. Keep the prior tag rejected.
The mismatch test now checks the pinned baseline instead of a stale literal.
Local pytest on draft capture, release authority and upgrade smoke tests:
277 passed. Public update availability still requires registry verification.

Use a fresh runner output directory for each reproducible build. The source
binding step rejected a previous run's output directory; rerunning both
builds in an empty runner passed without weakening the guard.

## 2026-12-16: Bind image transport and task limits to the actual request

The vision tool checked a model suffix but could still use a remote host.
Require an explicit loopback endpoint, recognize case and surrounding
whitespace on cloud tags, and disable environment proxies and redirects for
local image requests. Only a direct operator command can opt into cloud
vision. Test the actual client parameters, including typed PDF consumers.

Flash context accounting reinterpreted adaptive budgets as stale settings,
reporting a million tokens for a 32K request. Apply stale-setting handling
once and never overwrite the Flash task budget with the native ceiling.
Six regression cases failed before the repair. Local pytest on DeepSeek,
context accounting, profiles, model info and PDF artifacts passed 140 tests
afterward. These fixtures do not qualify a live provider.

## 2026-12-16: Check the website lockfile even on CLI changes

The local website job passed rendering and lint but failed `npm audit` on
Vite 8.1.6 and nested semver 6/7 copies. Update Vite to 8.1.7 and refresh
the affected semver lines to 6.3.2 and 7.8.6 without a forced upgrade.
`npm audit --package-lock-only` reported zero vulnerabilities locally.
Keep the full clean-install, build, test and audit gate: advisory data can
change without a source change, and a clean audit does not test deployment.

## 2026-12-16: Verify the stream boundary and the serialized tool list

An Ollama stream could end without completing, and a cloud tag reached
through a local daemon inherited a local context budget. Require a terminal
event on framed streams, accept an omitted stop reason on explicit completion,
and never replay a partial tool batch. Only a text cutoff can request a single
tool-free continuation with verified overlap. Set task budgets independently
of credential routing and keep explicit user choices.

Adding the shell to the core schema can crowd out the mail route. Test both
together and test explicit class restrictions separately. Catalog guidance
belongs on catalog tasks; keep the privacy boundary on all tasks. Neither
tool visibility nor a workload hint grants permission.

Local `pytest tests/test_deepseek_runtime.py tests/test_context_accounting.py`
went from 31 failures to 67 passes. These fixtures test request shape and
failure handling, not hosted model quality or long-context recall.

## 2026-12-11: Keep reference metadata separate from routing permission

Remote routing could include catalog candidates, and a local decision could
forward recommendations through model tools and checkpoint details. Check
the destination on each attempt, including fallback. Only an explicit boolean
`decision_share_reference_metadata: true` permits sharing reference metadata
with a remote coordinator or in model-visible routing results. This setting
does not authorize a remote request or protect text supplied by the caller.

Title ranking also missed exact IDs, and hash-checked edits could overwrite
generated views. Match whole IDs after eligibility checks and reject edits to
generated views even with a current hash. Keep tests for near matches,
ineligible records, and remote failure followed by local fallback.

Review follow-up: removing recommendations did not remove the underlying
reference votes or the digest of the catalog-bearing routing request. A
checkpoint created before sharing was revoked also retained the old prompt
and diagnostic payload. Limit model-visible routing judgments to route and
fit by default, and check sharing again when serving cached results. Preserve
the caller's actual answers, even when a question is named `algorithms`.
This cannot retract a previously delivered response. Match literal kernel
names before their individual words so a shorter ID cannot take precedence.

Local verification: `python -m pytest -q tests/test_algorithm_catalog_tools.py
tests/test_decision_catalog.py tests/test_decision_checkpoints.py
tests/test_decision_coordinator.py` passed all 166 tests after seven failing
regression cases reproduced these issues on the initial review head.
Provider fixtures do not establish live inference or hosted qualification.

### Pre-push dependency checks

The locked audit environment still resolved filelock 4.2.4. Refreshing just
that lock entry to 4.5.1 cleared the frozen requirements audit; the eight
supply-chain tests passed. Keep audit tools outside the Python 3.10 dev set.

The website lock included affected cross-spawn, terser, minimatch, glob and
ws versions. Update the vendored adapter's exact glob dependency and its
consumer test together. Check both minimatch 11 consumers and both ws
consumers; a top-level update alone can leave nested versions unchanged.
The local lock-only npm audit reported zero vulnerabilities. Keep install,
build and behavior tests separate from dependency audits.

The gateway's Go 1.26.11 standard library also failed `govulncheck ./...`
(GO-2026-7049, GO-2026-7051, GO-2026-7052). The same scanner reported no
vulnerabilities with Go 1.26.12. Move the module, CI toolchain and pin
assertions together; retest with the pinned toolchain and regenerate local
qualification rather than treating an isolated override as the fix.

## 2026-11-07: Review Partial Handoffs At Every Exit

**Confirmed issues (PR #96):** A signed Agent Block that exhausted its work
iterations called the tool-free summary helper outside its contract tracker and
model-round journal. The progress-stall path already withheld that call, but the
ordinary exhaustion path did not. Separately, an ordinary exception from the
partial stream's `close()` escaped its `finally`, replacing either the useful
partial answer or the original `KeyboardInterrupt` and its cancelled status.

**Repair:** Contracted blocks return an explicit host-generated incomplete
outcome instead of an unbudgeted summary inference. Retain earlier progress
under an explicit unverified label for the authorized downstream finalizer.
Ordinary, non-contractual
blocks retain their tool-free partial summary. Catch and debug-log ordinary
teardown errors without swallowing cancellation or replacing the partial result.
Authorization, mutation verification, protected memory and speech integrations
are unchanged.

**Executed regression evidence:** Four new cases in
`tests/test_runtime_stream_recovery.py` initially produced three failures and
one non-contractual control pass. After repair, the recovery/progress/startup
group passes all 48 cases, including signed exhaustion, preserved ordinary
summaries, teardown failure and cancellation. Repository Ruff and the 80-file
runtime mypy contract pass. Refresh all enclosing producer artifacts before
the final full suite; never reuse the earlier review head's CI status.

The first M8 producer and its unchanged focused-command diagnostic failed the
existing pipeline-finalizer fixture, which indexed a third call for the now-
forbidden summary inference. The isolated failure was reproduced. Update that
fixture to two authorized calls and assert preserved progress, explicit
unverified/incomplete labeling, partial status and the downstream finalizer.
Keep the failed report and diagnostic; no gate or trial count is reduced.

**Final local qualification:** The complete Python 3.11 suite passes 7,700
tests with 45 skips, three existing JUnit-format warnings and 71.32% branch-aware
coverage (57% required). Python 3.10 passes 54 focused cases with three audit-only
skips. Actual installed-source parity, Ruff, 80-file mypy, compile, locked and
installed Python audits, package/privacy checks and isolated wheel installation
pass. The target audit covers all 47 Python 3.10 distributions with no missing
or skipped packages. Fresh Nathan passes 17 probes and 31 workloads. M8 passes
nine local metrics with five external blockers and zero failures; M9 accepts the
fresh bindings while remaining blocked. The original owner inputs still match
their preservation inventory. This is local review qualification, not native
Windows/Linux, live-provider/speech, browser/signing or public-release evidence.

**Prevention and limits:** Check every loop-exhaustion and recovery exit against
the same budget/journal invariants. Resource cleanup must not replace the
primary outcome. These synthetic provider regressions exercise the real runtime
state machine, not live provider or speech-generation behavior. External
browser/signing gates remain separate, and no release or installation is implied.

## 2026-11-07: Isolate Runtime Repairs From Local Speech Work

**Scope:** Prepare the already-tested completion, inference-recovery, evidence-
progress and explicit startup-mode repairs for code review. The source checkout
also contains independent speech adapters and LFM3 audio work. A separate worktree
keeps those changes, the active installed runtime, private owner catalog and the
watchdog worktree untouched. Do not stage the whole original dirty checkout.

**Confirmed repairs:** Empty/reasoning-only replies need bounded inference-only
recovery before delivered output, never action replay. Automatic structural
verification needs a fresh final answer, not discarded or stale progress text.
Interrupted text needs an incomplete marker. A liveness guard must count new
evidence and effects, warn for an independent permitted route, and hand off
persistent repetition without claiming completion. An interactive startup-mode
preference cannot become an inherited model/one-shot/delegated authority grant.

**Dependency boundary:** Preserve Python 3.10 runtime/dev support while requiring
Python 3.11 for the opt-in repository audit group. Retain the patched filelock
and msgpack lock entries and exercise the actual cache consumer. Runtime exports
must not gain audit-only dependencies. No advisory ignores or weakened flags.

**Verification contract:** Test this extracted branch rather than copying the
installed runtime's historical receipts. Register new source/test dependencies
in every enclosing qualification manifest, run the real producers, append only
fresh content-free evidence, and keep external browser/signing gates blocked.
Use the existing verified local-CI status for the exact pushed commit; no hosted
Actions, tags, release publication, launcher replacement or speech generation.
Fresh producers passed 17 correctness probes and 31 workloads; M8 reports nine
local passes, five external blockers and zero failures. M9 accepts their fresh
ledger bindings while remaining blocked. The initial overlapping full-suite run
had 7,694 passes, 45 skips and two stale-artifact failures; retain that failed
receipt separately rather than treating it as a successful final run.

**Executed checks:** Ruff, the declared mypy contract plus the new stream module
(80 files), compile, public source/history/artifact scans, wheel/sdist metadata
and isolated wheel installation pass. Locked and installed modern dependency
audits report no known vulnerabilities. Python 3.10 has 49 focused passes and
three audit-only skips; auditing all 47 installed target distributions reports
zero vulnerabilities, with no missing or skipped distributions. Content-free
before/after inventories match the original working trees, launcher, owner
catalog, speech sources and both LFM3 model manifests. These preservation checks
are not a new speech-generation or live-model qualification.

**Final settled-tree gate:** `ALGO_TEST_REQUIRE_RIPGREP=1 .venv/bin/pytest tests
-o addopts='' -q --cov --cov-branch --cov-fail-under=57` passed 7,696 tests with
45 skips and 71.32% branch-aware coverage. Three existing JUnit property-format
warnings remain non-failing. New qualification artifacts retain their current
source digests and external blockers. This result supersedes neither the failed
pre-refresh receipt nor the separate installed speech-enabled runtime identity.

## 2026-10-23: Preserve Meaning Across Runtime Truncation And Compaction

**Symptom/cause:** Text reads could exceed the actual tool transport and lose
their continuation marker. Malformed summary payloads were accepted as successful
strings, and fallback degradation disappeared after persistence. Managed worktree
exclusions differed between ripgrep and the Python fallback.

**Repair:** Bound the read body and continuation together; count only delivered
characters in the resumable cursor and keep protected descriptor reads. Validate
nonempty string summaries and persist a model-visible degradation marker through
later compaction without weakening Continuum projection rules. Share managed
directory exclusions without hiding unrelated hidden source directories.

**Integration:** Reserve the explicit Jev boundary and native mail bridge within
the existing declared-class ceiling. Preserve the complete 420-row benchmark by
joining two bounded reads before parsing, without loosening thresholds. Accept
only the two known host-side Continuum pagination operations in the compatibility
test; do not expose them as model tools. Refresh the verified Certifi, Go, Next,
and Vite security pins without unrelated dependency upgrades.

**Clean-install catch:** A cold `npm ci` omitted the locked macOS Rolldown
binding because the lock assigned it a Linux musl restriction; Android also
incorrectly carried glibc. Published npm metadata has neither restriction.
The exact origin of the contaminated lock metadata is not established. A new
regression failed before removing only those two fields; a fresh install then
resolved the native binding. Do not infer clean-install success from a warm
dependency directory, broaden install-script permissions, or remove Linux's
legitimate GNU/musl selectors to make a build pass.

**Verification:** The new runtime regression file has 45 cases. Qualify this
repair-only review tree separately from the locally installed tree containing
speech changes; never reuse a report digest from a different source. Local CI
results and source-bound qualification are recorded with the review. Existing
external browser/signing and platform qualification limits remain in force.
Executed `pytest tests/test_runtime_review_regressions.py
tests/test_continuum_tools.py -q -o addopts=''`: 63 passed. Clean `npm ci` followed
by `npm test`, `npm run lint` and `npm audit`: build/21 tests/lint pass, zero known
vulnerabilities. Real Nathan `--refresh` passes 17 correctness probes/31 workloads;
the real M8 runner reports nine local passes/five external blockers/zero failures.
The first full Python run had 7,632 passes and one stale-report failure; preserve
it as failed evidence, refresh through the producers, then run the final suite
including all currency checks. Do not change assertions to admit stale reports.

**Prevention:** Test whole-file reconstruction after the actual tool-message
transformation, malformed success payloads, durable degradation, and tool-schema
budget interactions. Use a separate review worktree for overlapping unrelated
changes. Keep private catalogs, credentials, installed runtimes and watchdog work
out of the patch. Local CI is not hosted qualification or publication.

## 2026-10-23: Qualify Every Catalog Read Route And Each Stacked PR

**Symptom/confirmed cause:** The fixed catalog pager was transport-safe, but the
separate owner-pattern reader sliced only its body. Provenance headers overflowed
the requested budget, and long patterns lost text at the runtime cap without a
partial-result warning. Nine synthetic tests produced eight failures and one
complete-read control pass before repair; no private owner catalog was inspected.

**Repair:** Budget the complete redacted pattern result against both caller and
runtime limits. Keep an explicit truncation notice and point to bounded catalog
pages; refuse an unusably small budget without returning private body content.
Descriptor-bound fixed-resource reads, approvals and log suppression are unchanged.

**Stacked-PR admission:** A later PR contained verified dependency fixes while
its prerequisite still had the old vulnerable pins. Move those exact dependency
updates, native-binding metadata regression and known Continuum host-transport
compatibility test into the prerequisite so its own local gates can pass before
merging it. Do not waive its audits in anticipation of a later merge.

**Fresh-audit follow-up:** The later npm audit newly reported
GHSA-mrhx-c7xc-m3w5 for Zod below 4.6.6. Its installed ESLint consumer's
bounded arrays/sets/maps still walked ten elements before reporting size
failure on a tiny fixture. Update only the transitive Zod lock to 4.6.7 and
verify the actual consumer rejects oversize before visiting elements while
accepting in-bound input. The regression failed before reinstall and passes
afterward. No deployed exploit or safety for unbounded schemas is claimed.
Maintainer fix: https://github.com/colinhacks/zod/commit/a0ebf970f2d752e5f58527cd2942ff48be4f46bd.
Also retain the initial install-parity/M8 refusal caused by editing the shipped
template after installation; reinstall after all mapped source edits before
running qualification. Neither failure is relabeled as a pass.

**Verification:** `pytest tests/test_algorithm_catalog_tools.py
tests/test_continuum_tools.py -q -o addopts=''` passes 74 cases after reinstall.
The new cases cover caller/default/maximum/dynamic transport bounds, Unicode,
tiny-budget refusal, honest partial results and complete reads. Full local CI
and exact-commit source binding are recorded with each PR after real report
refresh; earlier failures remain separate evidence, not passing results.

**Prevention/limits:** Review every route to a resource, not only the newest
typed pager. Preserve separate test/qualification evidence for each stacked head.
Use CI-skip messages for both pushes and merge commits under local-only CI.
Inspect workflow names/events before claiming that all Actions were skipped:
the reviewed merge skipped repository CI, but GitHub still created two dynamic
Go/Python dependency-graph bookkeeping runs. Both completed before cancellation;
their timing API reports zero billable milliseconds each. Do not disable
dependency-security coverage or alter unrelated watchdog controls to hide these
platform jobs. Keep them distinct from locally executed qualification gates.
No owner catalog, speech work or watchdog changes; no publication or external
platform/browser/signing qualification is inferred.

## 2026-10-17: Catalog Pagination Must Survive The Runtime Transport

**Symptom/confirmed cause:** PR #94's direct catalog paging test reconstructed
the source, but the real dispatcher passes results through a 20,000-character
message cap. A permitted 32,000-character request returned a 24,377-character
JSON result on a synthetic fixture; the consumer truncated it. JSON escapes can
also overflow the cap at the default 16,000-character request. The old
`next_offset` described undelivered content, so direct-function correctness did
not establish lossless agent pagination.

**Repair:** Retain the existing global result cap and requested character bound.
Size the entire serialized page, including metadata and escapes; shorten content
with a bounded binary search when needed. Derive `next_offset` from the actual
included characters. Fail explicitly if metadata leaves no room for progress.
Use the runtime's shared cap at invocation time without a top-level import
cycle. No arbitrary file access, permission widening or owner-data publication.

**Actual verification:** A new real-dispatcher regression first failed on the
old installed package (one passed/one failed before stopping). After reinstall,
all 47 catalog cases pass, including six full reconstructions across default/
maximum page requests with plain, Unicode and JSON-escape-heavy text. Additional
tests cover metadata budgeting, a no-progress refusal and at/beyond-EOF reads.
The assertions consume the model-facing message, require unchanged transport
content and verify every offset and full-file digest. Final local CI results and
the review/merge state are recorded separately after source-bound qualification.

**Prevention/limits:** Test typed tool results after the real consumer's
transformation, not only before it. Keep privacy, exact operation and serialized
transport checks distinct. Preserve the private catalog and separate watchdog;
local tests do not qualify external platforms, native signing or publication.

**Local-CI admission:** The owner explicitly approved replacing the ten
GitHub-Actions-bound merge checks with one verified local-CI gate. Retain active
PR/thread-resolution, up-to-date-branch, deletion and force-push protections,
with no bypass actors. Bind the local status to the exact reviewed commit and
link the actual commands/results; never impersonate hosted platform checks or
post success before qualification. Keep the initial 300-second M8 timeout
distinct from its completed same-source retry: nine local metrics pass, five
external metrics remain blocked and none fail. Machine load was observed, but
the exact timeout cause remains unknown. Gate approval is not applied policy,
a merge receipt, independent attestation or permission to publish.

## 2026-10-17: Catalog Discoverability Needs Real Protected-Mode Readback

**Symptom/cause:** Original queries `decision intervention budget` and
`context reduction specialization` ranked P5/H20 at 21/13 in the complete
catalog. BM25 keeps hyphenated compounds, while curated field matching already
splits them; natural subsection labels alone improved only P5 to eighth. Title
and heading weighting left the relevant subcontracts undiscoverable. Separately,
Continuum correctly excluded the config root, so an isolated unprotected index
did not prove the real tools could search the owner catalog after refresh.

**Repair:** Keep IDs/statuses and main title phrases; make both titles describe
their actual subcontracts and use natural subsection labels. For explicit
reference-tool search/read only, reconstruct the fixed owner catalog with the
existing descriptor-bound reader, current source hash and shared catalog parser.
Read by exact typed pattern ID, never a cached path. The public index is still
refreshed normally; owner records are a disclosed query-time projection, not
persisted bodies, automatic context, arbitrary root access or mutable memory.
Unsafe existing files fail closed; missing files do not restore stale records.
Search/read policies classify reference output as sensitive and suppress raw
tool logs, matching the fixed catalog tools rather than logging private bodies.
No new embedding calls, thresholds, providers or public personal-data payloads.

**Verification:** Red tests reproduce missing protected-mode search/read and
refresh counts on the prior installed package. New synthetic cases cover the
original query strings, source replacement/removal, path-forged index rows,
unsafe links/encoding/duplicate IDs, kind/harness filters, nonpersistence and
exclusion from automatic context. Final exact-source tests, installed readback
and refresh receipt are reported separately after qualification; source edits
or a model judgment alone are not live repair proof.

**Prevention/limits:** Exercise the actual installed protected-mode tools with
the original queries, not just a constructed index. Keep historical failure
measurements, semantic relevance and exact operation/permission tests distinct.
The two catalog methods remain proposed; better retrieval is not evidence their
algorithms are implemented or effective. Preserve the separate CI watchdog.

## 2026-10-16: Owner Catalog Access Must Have An Admitted Native Path

**Symptom/cause:** The prompt advertised reading/updating `<config>/ALGO.md`,
but ordinary filesystem tools correctly denied both workspace escape and the
protected config root. YOLO did not and should not waive protected-root rules.
The prior live test covered synthetic workspace files, not this owner-catalog
workflow. A catalog move alone would leave normal workspace scope unresolved.

**Repair:** Keep the owner file in place. Register `algorithm_catalog_read`
and `algorithm_catalog_edit` as fixed-resource native tools without arbitrary
path arguments. Reuse bounded no-follow/single-link state reads, private atomic
writes and cross-platform locking. Reads page by Unicode character offset and
return the complete byte hash. Edits require action-time approval, the expected
hash and exactly one old-text match; reject stale/ambiguous/oversized edits and
read back the published bytes. Discovery, prompt guidance and harness tool class
agree. No general filesystem exception, new memory backend, migration, catalog
publication or custom kernel inclusion. Preserve reference-only evidence states.

**Verification:** New runtime tests exercise execute/YOLO, action-time versus
session approval, protected siblings, paging, symlink/hardlink/special-file
rejection, a descriptor-open swap, concurrent stale edits, input/size limits and
post-write mismatch reporting. Initial targeted runs passed 267 surrounding
cases (one platform skip) and 87 context/tool cases (three existing JUnit
warnings). The first full run passed 7,566/skipped 45 and correctly failed two
stale source-bound reports plus a prompt wording assertion. Restore the truthful
read/update wording and regenerate reports through their real producers after
source freeze; never paste new digests into old measurements. Local mypy and
Ruff passed. Final qualification and installed-runtime results are recorded in
the scoped delivery receipt, not inferred from these intermediate checks.
An additional red/green regression caught overlapping anchors (`aa` in `aaa`):
`str.count` counts only nonoverlapping matches. Check for a second match starting
one character after the first; reject ambiguity before publication. Stop the
old-source test run and regenerate the exact-source reports after this repair.

**Prevention/limits:** Test advertised resource operations through the real
dispatcher, not only file existence or prompt text. Exact hash/lock protection
serializes cooperating writers, not arbitrary hostile same-UID programs. Failed
or uncertain writes require reconciliation before retry. Missing owner catalogs
are explicit; the empty public starter is never silently used as personal data.
The existing shell/browser/memory restrictions and routing thresholds remain.

## 2026-10-16: Task-Specific Prompt Guidance And Content-Free Diagnostics

**Symptom/cause:** A conversational question received unrelated PDF, xAI and
harness tutorials. Interactive prompt assembly appended them unconditionally.
A Jev routing abstention was visible too, but it was not a provider outage:
the coordinator consulted successfully and continued main-model judgment below
the unchanged routing threshold. Broad memory has several possible causes;
this pass does not establish or change the owner's actual project selection.

**Repair:** Keep Jev's bounded-decision, locality, uncertainty and verification
contract always present in shorter wording. Select optional, unchanged PDF/xAI
tutorials and harness instructions from explicit task intent, active xAI route
or tool calls belonging to that exact user turn. Do not use retrieved/tool
body text or unrelated prior turns as activation authority. Tutorials neither
select tools nor grant permission. Keep discovery, protected identity, memory,
mode policy, attempt recovery and execution enforcement intact.

Add process-local `/context status` estimates for core/identity/memory/summary/
ledger/task guidance and build time, with content-free scope/project-selection
counts after both Continuum packets validate. Do not retain bodies, IDs, paths
or queries in these diagnostics, persist them in config, filter required memory
or change stored applicability. Bind the new helper and regressions into both
source-bound qualification inventories.

**Verification so far:** Pre-change targeted baseline passed. First affected
suite passed 303 tests, including Jev, guidance coherence, protected memory,
agent-loop accounting and telemetry. Under the same deterministic fixture,
interactive prompts changed from 3,598 to 3,022 estimated tokens on macOS/Linux
shapes and 3,631 to 3,056 on Windows; automated prompts changed from 1,584 to
1,410 and 1,618 to 1,444. These are approximate text-token counts, not provider
tokenization, measured model latency, or live task-quality improvements. A
relative-only one-shot size assertion falsely rejected the improved interactive
prompt; use explicit tighter absolute ceilings plus the remaining relative
check. Final affected regressions pass 312 tests, including compaction and two
actual agent-loop intent cases. A separate 51-build-per-case comparison with
the exact released module shows estimated reductions 16.72% ordinary, 13.00%
PDF, 12.21% xAI, 13.67% harness and 5.41% combined; build medians rise by a few
microseconds, so no model-speedup claim is made.

**Qualification ordering:** Initial full runs correctly rejected stale source
receipts, then one audit saw new reports before their ledger rows were updated.
This was local CI sequencing, not a reason to weaken digest checks. Freeze
source, run the real Nathan/M8 producers, append exact raw-byte digest rows,
regenerate the blocked M9 audit, verify currency, then run full CI without
changing source or evidence. All 44 postwrite evidence regressions pass. The
stable full-suite rerun passes 7,536 tests/45 skips, with 73.41% branch-aware
coverage against the unchanged 57% floor. Three existing JUnit `record_property`
warnings remain. Retain external/native/public-claim limits.

**Final local checks:** Frozen non-editable installation and
`scripts/oliver_installed_source_parity.py` match all 273 Python files.
`ruff check algo_cli tests scripts`, workflow mypy (78 explicit targets) plus
the new helper, compilation, public source/history scans, version validation
and locked Python/Rust/Go dependency audits pass. Rust nine tests/clippy, Go
1.26.9 race/vet (70.6% coverage), website build/20 tests/lint/zero advisories,
Swift tests/release build, 30 replay-store process-kill trials and both disabled
native-boundary probes pass. Build/public-artifact scan/metadata validation and
isolated wheel install pass without installing the owner launcher.

Real producers refresh Nathan's 17 correctness/31 workload pass and M8's nine
local passes/five external blockers/zero failures. Exact raw-byte ledger entries
and the blocked M9 audit verify; public-claim eligibility remains false. Full
CI command: `PATH=/opt/homebrew/bin:$PATH ALGO_TEST_REQUIRE_RIPGREP=1 .venv/bin/python
-m pytest tests --cov --cov-branch --cov-fail-under=57` with verbose/JUnit/coverage
reporting and existing timeout settings. Receipts:
`/private/tmp/algo-context-full-stable.xml`,
`/private/tmp/algo-context-stable-coverage.xml`,
`/private/tmp/algo-context-measure-report.json` and
`/private/tmp/algo-context-targeted-final.xml`.

**Prevention/limits:** Regress task/route/discovered-tool activation, old-turn
and tool-body isolation, exact memory payload preservation, failed-validation
diagnostic clearing, non-persistence and source-accounting sums. Preserve all
Jev routing thresholds, authorization and required memory. Published `0.20.3`,
normal launcher/config and separate watchdog work remain untouched; restart
and installation of this local source are not claimed.

**PR #93 review follow-up:** Executable regressions reproduced all four review
findings: a standalone `vision_describe` call incorrectly implied PDF work;
`knowledge base` and `XAI_API_KEY` requests missed the intended tutorials;
context status hid the calculated effective project count. Remove the generic
vision trigger, recognize the explicit request forms (including `knowledge-base`),
and display per-scope effective counts or `global/unfiltered` for a null selection.
Keep PDF guidance after real PDF tool use and preserve both-scope memory packets.
The test-first run failed six cases across those four findings; after repair,
all 67 guidance/accounting cases pass (three existing JUnit metadata warnings).
Console assertions normalize line wrapping rather than requiring a wide terminal.
Jev's scoped review supported these repairs; advisory output did not replace
the reproductions. After source freeze, actual Nathan regeneration passes all
17 correctness checks/31 workloads; M8 retains nine local passes/five external
blockers/zero failures. Append exact raw digests to the ledger, regenerate M9,
and verify artifact currency before full CI. The review rerun passes 7,543
tests/45 skips with 73.42% branch-aware coverage and three existing JUnit
warnings (`/private/tmp/algo-pr93-review-full.xml` and coverage XML). Ruff,
the 78-target workflow mypy contract plus the helper with the same flags,
compilation, installed/source parity, public source/history/version scans,
locked Python dependency audit, distribution build/scan and `twine check` pass.
Required hosted checks must still pass on the pushed repair commit before
merging; no watchdog or publication changes are part of this repair.

## 2026-10-16: Refresh Chrome Package And Coupled Qualification Pins

**Symptom/cause:** Protected-main qualification passed with Chrome
`155.0.8059.39`, but Google's live Linux stable record already served
`155.0.8059.84`. The older patch was within the unchanged 72-hour update-lag
policy; that is not evidence of running the latest patch.

**Repair:** Refresh the exact `.84-1` Google package, checksum, official serving
timestamp `1792096815149`, installed Debian inventory, SBOM identity, image
labels, producer and hosted validator together. Preserve dated evidence and
excluded native-browser status. Advance the intentionally newer upstream test
fixture to `.85`, rather than accidentally turning it into an older version.
Add an explicit package/label/timestamp/validator coherence regression.

**Verification/limits:** Google's VersionHistory API reports serving start
`2026-10-15T20:40:15.149737Z`; the completed official package download hashes to
`8fbd2ae69cdf7ee98b7513c3396a7b5e06f974f8625fdd590df3091dd0c3e9de`.
The actual pinned-snapshot Linux/amd64 install measures 228 packages, digest
`4779f4f74c15f10d31f563163f47e317b5800d1f78dbb8dd90c7ac971d78e70b`.
The complete local Python suite plus both postwrite evidence checks passes:
7,513 passed, 45 skipped, zero failures/errors; cumulative branch-aware coverage
is 71.07% against the unchanged 57% floor. Ruff, 274-file typing, compilation,
installed parity, public source/history scans and locked Python/Rust/Go audits
pass. Rust nine tests/clippy, Go 1.26.9 race/vet (70.6% coverage), website
build/20 tests/lint/zero advisories, Swift 89 tests/release build, 30 process-kill
trials and disabled-native boundary probes pass. Actual M8 regeneration has
nine local passes/five external blocks/zero failures; the source-bound blocked
M9 verifies. Nathan's unchanged source-bound report verifies without needless
regeneration. The first full-suite attempt stopped before collection because
Codex's `rg` adds a revision suffix; explicitly selecting Homebrew's exact
`15.2.0` binary passes the unchanged tool preflight. Receipts are
`/private/tmp/algo-chrome84-full.xml`, `algo-chrome84-postwrite.xml` and
`algo-chrome84-complete-coverage.xml`. Exact-new-source hosted Windows/browser
qualification is separate and pending. Local AMD64 emulation is inventory
evidence, not hosted containment proof. No publication, native-feature
enablement or watchdog change is included.

**Prevention:** Check current upstream release evidence before freezing source;
measure package inventories rather than inventing their digests. Treat the
package, provenance metadata and fixtures as one reviewed change, and qualify
the resulting exact source without weakening freshness or permission gates.

## 2026-10-15: Windows Journal Lock Ancestry Traversal

**Symptom/evidence:** Exact-main CI `38843067515` passes the Windows functional
suite (6,287 passed, 1,034 skipped) but its separate model-free latency gate
fails: workload p95 4,028.1325 ms exceeds 3,500; first-action p95 1,409.7908 ms
exceeds 1,000. All 17 correctness probes pass. The five-workload diagnostic
records 90 state locks, 180 complete ancestry traversals (360 generator entry/
exit calls), and 4,590 DACL checks. Profile timing does not establish the cause
of every slow-tail sample or qualify a repair on Windows.

**Confirmed cause/repair:** Each existing external journal lock first calls
`_ensure_windows_real_directory`, validating and releasing its entire parent
chain, then immediately repeats that walk in the actual handle-pinned lock
guard. An existence probe is not authorization: let the live guard perform the
single complete validation before lock-file access and hold its no-delete-share
handles through unlock and exit checks. Keep missing-parent preparation, private
config-directory canonicalization, fresh ACL/file identity checks, locking,
fsync and journal anchoring unchanged. Do not cache authorization or increase
latency thresholds. The measured duplicate is removed; residual Windows p95
behavior still requires native qualification.

**Verification:** The traversal regression fails before repair and passes after
a frozen non-editable reinstall. Portable tests bind one guarded traversal per
transaction, repeated fresh validation, missing/private preparation, guard
entry/exit failure propagation and denied-probe handling. New Windows-native
regressions cover held-handle rename rejection, ACL drift before/during a lock,
and junction refusal before lock creation; they are not counted as executed on
macOS. Focused config/journal/event-store/runtime tests pass after real Nathan
refresh. The intermediate stored-report freshness failure is expected after
source edits and is retained as a failed check, not relabeled passing.

**Final local CI:** Focused tests: 210 passed, 25 skipped. Complete runtime plus
both postwrite artifact checks: 7,512 passed, 45 skipped, zero failures/errors;
combined branch-aware coverage 71.07% against the unchanged 57% floor. The main
phase takes 244.374 seconds. All ten portable new cases run; the four native
Windows cases remain skipped on macOS. Ruff, CI-configured typing, compilation,
installed parity, source/history privacy and locked Python/Rust/Go audits pass.
Rust nine tests/clippy, Go 1.26.9 race/vet (70.6% coverage; cached unchanged Go
tests), website build/lint/20 tests/zero-advisory audit on Node 22.23.2, Swift
89 tests/release build, 30 process-kill recovery trials and disabled-feature
negative probes pass. Real Nathan: 17 correctness checks/31 workloads pass;
M8: nine local passes/five external blocks/zero failures; blocked M9 verifies.
The working-tree wheel built from its sdist passes metadata/public-content
inspection, isolated clean installation and all five upgrade paths from public
0.20.1, including repeat updates and preservation of 11 synthetic files plus
SQLite integrity. This uncommitted repair over `d4ceae9` is not an immutable
Git-commit-bound package qualification. Receipts include
`/tmp/algo-windows-latency-full.xml`, `/tmp/algo-windows-latency-postwrite.xml`,
`/tmp/algo-windows-latency-complete-coverage.xml` and the five
`/private/tmp/algo-windows-latency-upgrade-*.json` files. No native Windows
latency result is claimed; its original thresholds remain unchanged.

**Prevention/limits:** Avoid validate-close-reopen preparation when the actual
operation already owns an equivalent live guard. Count native traversals as a
deterministic regression, then measure latency independently on native Windows.
Do not trade away durability or namespace authorization for benchmark speed.
The watchdog checkout, normal launcher and saved owner state remain separate;
no hosted run, approval, tag or publication is included in this local repair.

## 2026-10-15: PR 90 Review Contracts And Cross-Platform Regressions

**Symptom/cause:** Four review findings were confirmed. A temporary test skill
root was not registered, so `/tmp` paths hit the sensitive-directory exclusion.
Editing the historical stock-prompt constant broke exact migration. Continuum
selection checked the request echo but not effective/unknown consistency. Skill
compatibility used filenames before source kind, rejecting wiki collisions and
missing renamed declared skills.

**Repair:** Register the fixture root without weakening path policy. Restore the
historical prompt constant and preserve custom prompts. Validate canonical,
distinct selection IDs, unknown membership and effective/request consistency;
retain explicit unknown/global fallback and legitimate dependency expansion.
Carry declared skill identity through Python and Rust; scope contracts to skill
records, rebuild identity-less configured source caches, and reject obsolete
native output before falling back to Python. Do not suppress unrelated records
merely because synthetic ranking metadata lacks a new cache field.

**Verification:** Linux-style `/tmp` reproductions fail before repair. The new
regression run records the migration, selection and identity failures before
source repair. Final focused tests: 286 passed, 21 skipped; Ruff, all-runtime
mypy (272 files), Rust nine tests and clippy pass. Real qualification refresh,
the complete suite and artifact bindings then pass: 7,498 passed, 41 skipped,
zero failures/errors across the runtime suite plus its two postwrite evidence
checks, with 71.07% cumulative branch-aware coverage against the unchanged 57%
floor. No tests are omitted; hosted CI runs the unsplit suite. Real Nathan has
17 correctness passes and 31 workloads; final M8 has nine local passes, five
external blocks and zero failures. All three artifact-currency checks and the
expected-blocked M9 verify after appending actual report hashes. Both real native
project-selection packets and renamed native skill admission pass. Source/history
privacy, compilation and installed parity pass. A stale installed documentation
resource correctly stopped an intermediate qualification; reinstall and verify
parity after every final resource edit, not just Python edits. Hosted results
belong to PR 90's exact-head checks, not this local receipt or a release claim.

**Prevention/limits:** Keep migration fixtures independent of mutable defaults;
test configured roots on both temporary-directory layouts. Check typed response
semantics, not just echoed inputs. Preserve declared identity across producer,
cache, refresh and read boundaries; keep source freshness separate from generic
ranking metadata. Jev supported the bounded findings and superset/fallback
contract, but tests determine validity. Merge only after required checks pass;
no publication, watchdog edit, approval bypass or normal installation is included.

**Hosted follow-up:** The first exact-head CI at `357f891` passed nine required
checks but Windows failed the existing one-shot prompt compactness assertion:
1,659 tokens was not below 45% of 3,672. The cause was duplicated product-owned
catalog reminders plus longer Windows shell guidance, not a provider outage.
Render the authoritative catalog section once, strip only exact owned duplicates
from the generated projection, and preserve saved/custom prompts and historical
migration constants. Keep the original 45% bound and all path/privacy guidance.
The new platform-shaped regression reproduces the Windows failure before repair;
after repair macOS/Linux record 1,584/3,598 tokens and Windows 1,618/3,631.
Focused tests pass (231 passed, 23 skipped); the three platform cases also pass
independently. Ruff and targeted typing pass. These are local results; a fresh
source-bound qualification and all required hosted checks remain necessary.

**Final local follow-up:** Product `e34cf07` completes 7,502 passing tests and
41 skips, zero failures/errors, across the runtime suite and both postwrite
evidence checks; cumulative branch-aware coverage is 71.07% (57% floor unchanged).
The runtime phase takes 247.648 seconds. Fresh Nathan again passes 17 correctness
checks and 31 workloads; M8 again has nine local passes/five external blocks/zero
failures. Both report consumers bind current raw hashes and blocked M9 verifies.
Frozen installed parity, source/history privacy, compilation, Ruff and the
CI-configured mypy options pass. Hosted CI must still qualify the next head;
local platform-shaped tests do not substitute for the Windows runner.

## 2026-10-15: Scoped Harness Guidance Port Without Watchdog Changes

**Symptom/cause:** Operational skills recommended retired memory routes and blind
mutation retries, catalog locations were duplicated, lexical retrieval was called
hybrid, project selection was missing, and decision diagnostics overwhelmed the
useful result. The running 0.20.2 tree also lacks newer public privacy/freshness
and decision-response fixes, so whole-file copying would regress 0.20.3.

**Repair:** Port only guidance-contract hunks onto public main. Keep existing
metadata redaction, staged native publication, backdated freshness invalidation,
typed provider checks, decision-verification guidance and applicability docs.
Preserve required memory, permissions, typed uncertainty and owner-only catalogs.
Keep the unrelated CI watchdog branch, source, workflows and evidence untouched;
qualify a clean review worktree, not the combined dirty watchdog tree.
Native records also retain the skill-contract field; otherwise current skills
would be rejected as legacy after optional native indexing.

**Verification:** Frozen, non-editable Python 3.11.15 full suite: 7,479 passed,
41 skipped, zero failures/errors in 315.699 seconds; 71.06% branch-aware coverage
against the unchanged 57% floor. Focused port tests: 276 passed; final guidance
and checkpoint tests: 85 passed. Ruff, all-runtime mypy (272 modules), workflow
mypy (78 files), compilation, source/history privacy and installed-source parity
pass. Real Nathan: 17 correctness checks and 31 workloads pass. Real M8: nine
local passes, five external blocks, zero failures. All three current-artifact
checks and expected-blocked M9 pass after binding both report consumers.
Website build/lint/20 tests and dependency audit pass (Node 26.4.0, not hosted
Node 22); Python, Rust and Go audits pass. Rust formatting/clippy/nine tests and
isolated native-to-Python skill admission pass. Go 1.26.9 race/vet pass with
70.6% coverage; local Swift 89 tests and release build pass. Unchanged watchdog
tests pass (54); byte/section comparison proves its work is preserved.

**Qualification setup:** The first M8 attempt failed because the protected
no-site bootstrap requires a real checkout-local `.venv`, not the external
temporary environment used initially. Reproduce the actual CI layout instead
of relaxing the check. Its dedicated reproduction passes after frozen local
installation. An interrupted diagnostic suite (exit 2) and the qualification
stopped before the native contract edit (exit 143) are not passes. Validate
installed resources with the runtime resolver and use the exact workflow
`--cov` setting. Jev supported the port/isolation strategy; it is not verification.

**Prevention/limits:** Compare connected hunks and newer invariants before any
source export. Rebuild evidence only after final source. The review push will
carry a CI-skip marker to respect local-CI-only scope; skipped hosted checks are
pending, not passed, and cannot authorize merge or publication. No release,
tag, main merge, saved setting or normal-launcher change is authorized here.

## 2026-10-10: PR 89 Decision Metadata And Retired Index Cleanup

**Symptom/cause:** Valid JSON with null or non-object Ollama `details` or Decider
`runtime` reached chained dictionary access and raised uncaught `AttributeError`.
A supported adapter without distributions could return `probabilities: null`,
but explicit choice policy also dereferenced it. Retirement caught `/code-rag off`
before clearing old consent/settings and purging persisted source indexes.

**Repair:** Validate discovery containers and Decider metadata at their adapter
boundaries; retain model/revision pinning. An unavailable choice distribution
produces a null derived choice, not invented confidence. Restore only exact
`/code-rag off`: disable and persist consent first, then use the existing bounded,
identity-checked purge. Report save/purge failure as incomplete and permit retry.
Other retired routes stay unlisted and rejected; no embeddings, memory fallback,
permission change, normal installation or publication is introduced.

**Verification:** New tests reproduced all four defects before source repair
(12 failures, one passing missing-distribution control). Focused decision,
coordinator, checkpoint, semantic, code-index and session-command suites:
`pytest -o addopts='' -q tests/test_decision_layer.py
tests/test_continuum_reference_runtime.py tests/test_decision_readiness.py
tests/test_code_rag.py tests/test_session_command_output.py
tests/test_decision_coordinator.py tests/test_decision_checkpoints.py
tests/test_decision_semantic_regressions.py`: 315 passed, 3 platform skips.
Repository Ruff and all 272 package modules pass mypy. Frozen non-editable
installed-source parity, compilation, source/history privacy scans and the locked
Python vulnerability audit pass. The complete workflow-matching run (`pytest tests
--cov --cov-branch --cov-fail-under=57 -vv --durations=25`, with the workflow's
120-second fail-closed faulthandler settings) passes 7,454 tests with 41 skips,
zero failures, 73.34% coverage and 207.67-second duration. The earlier complete
run also passes 7,454/41. Real refreshed Nathan passes; M8 retains 9 local passes,
5 external blocks and zero failures; M9 remains blocked. Prior evidence rows
are preserved. Hosted checks for the fix commit and merge are still pending.

**Prevention/limits:** Valid JSON does not guarantee nested schema validity.
Test null, missing and wrong-shaped metadata through status and actual decisions;
exercise distribution-free registered adapters through policy derivation. Feature
retirement must preserve explicit safe cleanup and its failure visibility.
Existing purge alias/hardlink protections and session authorization remain tested.
Jev 1.13.0 recommended boundary tests (288.351 ms); its repair-plan confidence was
0.4 and is advisory, not verification or merge approval.

## 2026-10-09: Core 0.20.3 Preparation And Chrome Inventory

**Symptom/cause:** The owner chose a fresh core CLI version with native features
disabled. Draft capture and its validator still hardcoded 0.20.2; advancing only
the package version would leave protected publication unable to capture the new
draft. Chrome refresh also requires a new installed-package digest, not merely
a version string.

**Repair:** Prepare version 0.20.3, align the tightly scoped capture/validator and
asset names, reject the old tag, retain approvals and artifact checks, and document
the core/native scope. Pin Chrome 155.0.8059.39-1 to Google's downloaded package
SHA-256 `c58aa0f2cd66179c9f050e062c882d27aa9b9f8c2b7c73fee3498560b5ed0b38`.
Run the pinned Debian snapshot installation to measure the 228-package inventory
digest `a23b5ee899f39f30cd7613a270f013b3a6c4819c299f0d2c3916c741c0f021c9`.
Bind source, fixtures, labels and SBOM version to that evidence and the official
serving timestamp 1791306547199 ms; preserve strict inventory and lag enforcement.

**Verification:** Metadata/capture/native-packager/privacy tests: 93 passed.
Browser image/hosted-report contract tests: 193 passed. Observe-only native-host
tests: 38 passed. Repository Ruff and installed-source parity pass. The first
browser test run failed because its synthetic newer-release and browser-major
fixtures still used 154; update those premises to 155, not the rejection gates.
Retain that failed receipt. Local inventory installation used AMD64 emulation;
this is package evidence, not hosted sandbox/security qualification.

**History boundary:** A fresh public mirror (348 reachable commits, including
advertised PR refs) passes the unchanged all-refs scanner. The five original
local findings were not reproduced there. Select normal protected PR integration
onto audited public main rather than rewriting already-clean public history.
This does not prove absence or erasure of unadvertised caches/forks.

**Prevention/limits:** Keep version, capture, assets and source bindings aligned.
Compute inventory digests through actual installation. Native protocol remains
disabled; full final-source local/hosted qualification and public delivery are
still required. No hosted pass, tag, publication or normal installation is
claimed by these preparation checks.

**Final-suite follow-up:** The first complete run reached 70.91% coverage but
failed one repair-message assertion: Rich wrapped the long temporary backup path
inside its filename. Assert the full path after removing rendering line breaks
and exercise widths 40/80/160; all 17 CLI configuration tests pass. Retain the
original failing receipt, and require a new full run rather than relabeling it
green. Also correct the memory operations document from fifteen to sixteen tools
and explicitly document the already-wired applicability operation; its curated
contract now checks that description. Refresh source-bound evidence after the
contract edit before final qualification.

**Integration review correction:** A fresh comparison against public main found
that reviewed security commit `29e1598` was on a separate branch and absent from
the candidate source. Transfer its bounded OAuth callback server/handlers, native
connector metadata projection, gateway Bearer authorization and corresponding
tests. Adapt Python index normalization/staging to the current core-only harness,
retaining existing sensitive-path checks and adding no embedding calls or
memory backend. Include new helper/privacy/semantic source and tests in the M8
manifest. Rust now passes eight tests; Go race tests pass with 70.6% coverage;
OAuth/native-privacy focused checks pass with three platform-specific skips.
Branch existence and earlier green runs are not integration evidence. A complete
new final-source qualification is required; earlier receipts remain historical.

**Transfer test portability:** Legacy native-output mocks still wrote directly to
the canonical index instead of the new staged destination. Update them to follow
the actual command and assert canonical nonpublication plus staging cleanup.
Metadata reads are denied when the temporary path itself is sensitive (for
example the macOS `/private` alias), and otherwise return sanitized metadata;
assert both contractual outcomes without relaxing the path guard. Do not infer
an external-source permission policy from an incidental temporary-path denial.
Packaged documentation changes also require reinstall before parity checks;
declare only existing manifest files (the standard-library-only Go module has
no `go.sum`). Preserve failed receipts rather than bypassing these setup gates.

**Complete-suite transfer check:** The first integrated full run found one more
canonical-output mock in the pattern-catalog suite. Enumerate all three
`build_index_with_rust` callers, update the last mock to follow staged output,
assert canonical nonpublication and isolate its configuration directory. This
is a test-contract adaptation to the security repair, not permission relaxation.
The prior full run remains failed; require a new complete run on the corrected
integration commit before reporting local CI as passed.

**Hosted OAuth follow-up:** macOS CI on `b4ae295` failed during loopback connection
setup before partial-header verification. Inspection and a failing regression
confirmed that inherited `HTTPServer.server_bind` calls `socket.getfqdn`, which
can block before the capture loop enforces its deadline. That is a demonstrated
setup defect and a plausible contributor to the hosted reset, not proof of its
precise scheduler/network cause. Bind with `TCPServer.server_bind` and retain
numeric address/port metadata without reverse DNS. Keep capture and per-connection
deadlines unchanged; do not retry away or skip the failure. The no-DNS regression
and OAuth checks pass locally with three preexisting platform-specific skips.
Typing passes after explicitly normalizing the server-name metadata to text.
Refresh affected source-bound reports and rerun complete local/hosted CI before
claiming this successor qualified; prior hosted success/failure belongs to the
earlier commit.

**Second hosted diagnosis and Windows follow-up:** The DNS-free successor still
failed during macOS connection setup. Keep that failure; reverse DNS alone was
not its complete cause. Normalize the registered localhost listener to numeric
IPv4 without changing the registered redirect URI. Tests now use the listener's
actual ephemeral port and a readiness event, with direct numeric TCP connection,
rather than reserve/release/retry a port. Keep capture and connection budgets.
Windows additionally showed that shutdown did not reliably interrupt a buffered
read whose inactivity timeout had been overridden. Enforce remaining absolute
time before each raw receive, backed by the existing timer; a deterministic test
checks declining budgets and rejection before another receive at expiry.

Windows fixtures also assumed representable 10-nanosecond timestamps, POSIX
execute-bit chmod and modern-console dimensions. Use observed whole-second
timestamps, an actual read-only mode change, and compare both Rich legacy/modern
dimensions. Measure cancellation from injected interrupt rather than earlier
initialization; retain its five-second bound. Compact the shared semantic rule
without dropping constraints to retain the existing one-shot budget. Metadata
comparison revealed a separate stale-cache defect: changed/new source files with
restored or coarse timestamps must signal invalidation beyond the index's stamp.
Add a size-change/restored-time regression. Focused checks pass locally; require
new complete local/hosted source qualification before accepting this successor.

## 2026-10-09: Valid Decision Advice Is Not Semantic Verification

**Symptom/cause:** The supplied Jev trial contained well-formed, confidently wrong
shortest-path and probability answers. Type validation checks structure, not
truth; distribution concentration is not a correctness guarantee. The reported
shell denial was a normal-mode approval boundary, as the owner clarified, not a
YOLO regression or evidence of a provider outage.

**Repair:** Add a shared prompt rule, used in interactive and one-shot requests,
and explicit decision-tool guidance requiring authorized deterministic checks for
exact calculations. Preserve raw advisory answers, typed probability semantics,
routing thresholds and existing authorization/verification gates. Add enumerated
answer keys and synthetic wrong-answer tests through validation and actual
runtime dispatch. Do not alter shell approval rules to conceal missing checks.

**Verification:** Focused `pytest` over `test_decision_semantic_regressions.py`,
`test_prompt_rules.py` and `test_decision_layer.py`: 55 passed, zero failures,
errors or skips. Ruff passes on the five changed Python files. The dispatch
regression confirms that a successful, high-confidence decision cannot satisfy
verification after a workspace mutation. These tests use synthetic replies,
not live semantic qualification. Broader candidate CI is still required.

**Live operation follow-up:** The existing public eight-question fixture matched
all expected answers through Jev 1.13.0 (481.688 ms) and Clef-flash (8,400.440 ms,
including loading). The isolated actual agent loop, Kimi K3 via Ollama, received
a validated task checkpoint from Jev, then read the synthetic review fixture and
reported its source defect; 7,044.488 ms total, receipt/result checks passed.
The optional subsequent background checkpoint was not consumed before completion.
This verifies provider operation and initial checkpoint consumption, not the
previous mathematical counterexamples, universal background participation or
held-out accuracy. Normal owner configuration and shell policy were unchanged.

**Prevention/limits:** Keep exact answer keys machine-derived; distinguish schema
validity, model advice and observed execution evidence in every report. A prompt
rule mitigates misuse but cannot guarantee compliance or repair model weights.
No improved Jev mathematical accuracy, normal launcher update, hosted CI or
release is claimed by this repair.

## 2026-10-09: Independent Clean-History Candidate

**Symptom/cause:** Current source passed its privacy scan, but the all-refs scan
reproduced five private-residue findings in older blobs. An orphan branch in the
same Git repository would retain other reachable refs; changing detectors would
hide rather than repair the delivery boundary.

**Repair:** With explicit local-candidate/commit permission, export the reviewed
working source into an independent repository. All 821 source files matched
bytes/executable flags; original contents, dirty status, commit and refs remain
unchanged. No remote, push, tag, publication or normal launcher/configuration
change. Personal catalog/kernel data, Git history, environments and caches were
not exported. Candidate-only documentation explains its separate scope.

**Verification:** Source/history and built wheel/sdist privacy scans pass.
Frozen noneditable parity, Ruff, 271-module mypy, compile, version and locked
Python audit pass. Full Python: 7,382 passed, 42 skipped, zero failures/errors
in 395.463 seconds, combined coverage 73.22% against a 57% floor. One macOS alias
skip passed separately with the required `/var` layout. Rust format/clippy/seven
tests/audit pass. Go race/vet pass with 68.2% coverage; website build/eight
tests/lint pass. Actual source and limits are in `clean-history-candidate.md`.

**Qualification setup lesson:** The first external-environment attempt correctly
failed the no-site bootstrap's checkout-local locked-environment guard. Preserve
that failed/interrupted receipt, create a real frozen `.venv`, and rerun the
guard plus complete suite. Do not point the guard at arbitrary environments or
follow symlinks. Dedicated pytest base directories avoid unrelated old fixture
cleanup; rerun platform-path tests with the layout they actually require.

**Go follow-up repair:** Explicit candidate-only permission allowed updating both
module/CI pins and regression expectations from 1.26.6 to 1.26.9. The confirmed
cause of the audit failure was nine symbol-level standard-library advisories,
including GO-2026-6617; application exploitation was not independently proven.
Normal module-local `go version` and `go env GOVERSION GOTOOLCHAIN` report
go1.26.9 / auto without an environment override. govulncheck v1.6.0 `./...`
reports no vulnerabilities; `go test -race -count=1 -coverprofile=... -covermode=atomic
./...` passes with 68.2% coverage; the unchanged 60% floor and `go vet ./...`
pass. Keep CI/module/test pins aligned and rescan recurring toolchain advisories;
temporary override success is not proof of applied default pins.
The initial source-currency check correctly failed on the stale M8 receipt.
Rerunning the actual qualification produced nine local passes, five external
blocks and zero metric failures; appended new ledger rows, retaining old evidence
and statuses, then regenerated M9 with `--expect-blocked`. Final policy/M9 and
current-artifact checks: 82 passed, zero failures/errors/skips. Installed-source
parity, source/history/distribution privacy, Ruff and whitespace checks pass.
No new full Python run is claimed for this Go/config/test-only follow-up.

**Prevention/limits:** Scan every candidate ref and actual artifacts; preserve
original history privately, not inside the public candidate's ref graph. The
website follow-up below replaces the earlier 17-advisory blocker. External browser/signing
and hosted/public upgrade gates remain unqualified. Do not call this all-green
CI, deployed recovery or release readiness. Jev helped the bounded design check;
uncertain votes did not replace exact Git, environment or test evidence.

**Website follow-up, original promotion:** Update Next/eslint-config-next to
16.3.8, Cloudflare tooling to 1.63.1/4.149.0, sharp to 0.35.5 and compatible
transitives. An unpatched braces advisory propagated to eight remaining packages.
Replace only the two pinned synchronous glob callers with a limited adapter over
Glob 13.0.6 and patched brace-expansion 5.0.12, retaining lint rules and CommonJS
transformation. Independent executable review rejected the first Tinyglobby
attempt: unmatched class prefixes hid nesting, dot-dot switch keys changed,
wildcard symlink roots vanished and numeric ranges lost lint coverage. Final
regressions assert actual lint violations and execute the transformed module.
Check expanded alternatives before filesystem discovery; reject over-budget work
explicitly instead of silently truncating roots. Keep brace/parenthesis counts
separate so mismatched closers cannot erase another parser's nesting.

**Actual website verification:** Node 22.23.3/npm 10.9.9 clean `npm ci`, complete
`npm test` (20 passed, zero failures/skips), lint, full audit (zero vulnerabilities)
and `deploy:cloudflare:dry-run` pass. Both Next/Miniflare decoders expose sharp
0.35.5, librsvg 2.63.2 and working AVIF/SVG. No forced framework downgrade,
audit suppression, broad script-policy exception or production deployment. Restore
the known lock baseline and regenerate targeted resolution instead of removing
transport protections when new npm rejects cached remote specs; clear a stale
derived Fast Glob lock node and let npm regenerate its authoritative override.
Run installers before concurrent lint/build processes; rebuilding node_modules
during a lint run caused a transient missing-package failure, not a source defect.

**Promotion/prevention:** Apply only verified website files to the original
checkout after hash/mode comparison with its pre-edit snapshot. Preserve all
unrelated changes, saved configuration and launcher. Keep the adapter's explicit
supported interface under caller regressions on every dependency upgrade. A zero
audit is not compatibility proof or hosted qualification. Current CI/reproduction
details are in `website-dependency-repair.md`; clean-history replacement remains
a plan only, with no push/tag/publication or environment policy changes.
The resumed final Python run: 7,382 passed, 42 skipped, zero failures/errors,
212.663 seconds and 70.92% coverage. Ruff, 271-module mypy/parity, locked Python
audit, Rust format/clippy/seven tests/audit and Go audit/race/vet pass. Both
candidate and original website checks pass 20 tests with zero vulnerabilities.
Jev's final contract check was uncertain (0.55/0.49); actual executable evidence,
not those votes, establishes the result. Source/history/distribution privacy
remain separate checks; no hosted or signed-native completion is inferred.
The source scan also rejected npm-generated dependencies in vendor source.
Pack file dependencies with repository-local `install-links=true` and an explicit
package file list; move only owned generated outputs to temporary staging and
rerun clean installs/caller checks. Never whitelist generated author metadata or
disable the privacy detector. A regression verifies the installed adapter lives
under node_modules rather than linking back into source.

## 2026-10-09: Final Checkpoint Ownership And Deadline Audit

**Confirmed causes:** A future could complete after a polling timeout but before
`done()`, causing a false failed checkpoint. `close()` consumed and notified a
finished future after the final answer, although the main model had not used it.
A terminal SSE snapshot could finish without yielding another chunk, skipping
the continuation's last elapsed-time check.

**Repair:** Re-read a completed future without waiting; preserve real worker
timeout failures. Seal publication before closing, recording finished undelivered
results as `not_consumed`, not a successful decision or service failure. Keep
cancellation of pending publication and later provider dispatch. Check the receive
deadline before publishing any buffered continuation, even after a silent terminal.

**Verification:** Four deterministic regressions and the existing checkpoint/
stream suites passed. Real Astra on the repaired source recovered one injected
post-read stream interruption through exactly one continuation and one read in
13,582 ms; late evidence was honestly `not_consumed`. Final full/current-artifact
qualification follows below when its processes complete.

**Final audit qualification:** Frozen noneditable full Python: 7,383 passed,
41 skipped, zero failures in 138.627 s (`audit-final-complete-local.xml`).
Checkpoint/stream 184 and protection 117 focused checks pass; all three current
artifact checks pass. Source parity digest
`sha256:5fa20aeb9ea6ad5455946865ba93c4c006f49e0ca6dd9e2a6ebea4761a76c854`,
all 271-module mypy, Ruff, source privacy and locked audit pass. Honest M8/M9
external blocks and the historical privacy gate remain unchanged and unqualified
for publication. No product source edits occurred during the final full run.

**Prevention/limits:** Distinguish inference finished, result validated, result
consumed and action verified. Polling timeouts are not completed-worker errors;
closed turns cannot retrospectively use advice. No threshold, grant, default
model, action replay, private-data upload or release authorization was added.

## 2026-10-09: Installed Runtime Contracts And Qualification

**Causes:** Noneditable protected-search workers imported a different runtime
tree from their parent, then correctly rejected its identity. Editable tests
masked that mismatch. `RuntimeConsole.size` dropped Rich's setter. Continuum's
16th native operation was absent from this launcher. The nine-check lexical
scorecard still used a ten-gate validator and two consumers read obsolete
top-level discovery fields. Logo fixtures under `TERM=dumb` did not pin height.
A prompt test read an unrelated checkout and embedded a real machine path.
The locked urllib3 2.7.0 dependency had three current security advisories.

**Repairs:** Bootstrap isolated search from the parent's trusted package path,
retaining exact identity and protected-root checks. Restore size assignment and
use native FormattedText without palette changes; retain Python 3.10 TOML fallback.
Wire native `memory_set_applicability` with action-time authority, stable request
IDs, required nullable projects, strict input validation and independent exact
readback. Schema 3 scorecards explicitly declare nine active one-point gates
(maximum nine), not a denominator inferred from supplied checks; missing gates,
counterfeit evidence and critical failures still block. Repair focused discovery
consumers, isolate rendering dimensions and use a temporary Git fixture instead
of a personal checkout. Update only urllib3's lock entry to 2.8.0.

**Verification:** Package-wide mypy passed all 271 modules; Ruff and public-source
scan passed. Frozen noneditable dev/supply-chain installation passed source parity.
Protected-search regressions passed in that environment without relaxing policy.
The locked dependency audit changed from three advisories to none. Real Astra
agent runs verified decision-to-read (14,095 ms), injected post-read stream loss
with one continuation and one read (12,811 ms), and an injected provider timeout
handled without retry or false validation (15,882 ms). Fixtures were unchanged;
injected faults are not natural service outages. Qualification source manifests
now include decision modules; artifacts are produced by their real runners only.
Final artifact/full-suite results are recorded after their processes finish.

**Final local result:** Frozen noneditable full Python qualification with
`ALGO_TEST_REQUIRE_RIPGREP=1`: 7,379 passed, 41 skipped, zero failures in 145.432 s;
receipt `goal-local-final-green.xml` in the existing temporary qualification
directory. Focused runtime checks: 373 passed/one skipped; qualification artifact
checks: 152 passed. Package mypy (271 files), Ruff, installed-source parity, source
privacy scan, version check, locked dependency audit, Go race and seven Rust tests
pass. Reachable-history scan is still blocked by five historical privacy findings,
so these results are not an all-green publication gate or release authorization.

**Artifact follow-up:** Real runners regenerated current evidence after the
product source was frozen. Nathan: 17/17 correctness probes and 31 workloads pass;
M8: nine local metrics pass, five external browser metrics blocked, zero failures.
Append-only ledger rows preserve prior evidence, requirement statuses and false
public-claim eligibility. The M9 audit and all three stored-artifact checks now
agree with those exact files; this is not external-browser or release completion.

**Prevention/limits:** Qualify installed and editable paths, bind workers to the
trusted caller runtime, and test current producer/consumer contracts. Never use
personal workspaces as test fixtures, credit retired backends, inflate grades,
ignore advisories or copy old receipt hashes. Reachable history still contains
five historical privacy findings; do not rewrite it without authorization.
External browser gates remain separate from local runtime tests. No owner
settings/launcher change, commit, push, tag or publication.

## 2026-10-09: Partial Streams And Coordination Overhead

**Symptom/cause:** Answers stopped mid-word with `truncated_stream`. The SSE parser
decoded individual `data:` lines instead of complete events; valid multiline
completion envelopes reproduced the same error. Real missing-terminal streams
also stopped intentionally after partial text because same-request retries cannot
replay displayed output/actions. The original user's transport cause remains
unknown. Serial discovery added latency, and worker checkpoints waited on an
unbounded `Future.result()` before the next model request.

**Repair:** Parse bounded SSE frames; preserve EOF uncertainty. Allow one buffered,
validated text-only continuation in the main Codex runtime and unsigned blocks,
never signed unbudgeted runs. Preserve executed tools, cancellation, permanent
errors and mutation verification. Add a receive watchdog, configuration-bound
readiness reuse, fresh per-operation Ollama snapshots, bounded initial waiting,
nonblocking follow-ups and late-result/cancellation ownership. Huge numeric Jev
answers now reject without overflow; checked pipe handles and explicit external
companion imports satisfy their typing contracts.

**Verified evidence:** A real Astra call completed normally in 3,941 ms; a separate
injected EOF recovered via one real continuation in 5,724 ms. A real unpinned
Kimi/Jev agent review consumed deferral then validated evidence in 8,412 ms with
unchanged fixture bytes. Cold/warm repaired discovery measured 863/323/264 ms;
these are samples, not calibrated provider comparisons. Go race and seven Rust
tests passed; seven repaired source modules pass mypy and repository Ruff passed.
Final source: 589 focused tests passed; complete Python ran in 151.120 s with
7,340 passed, 41 skipped and the same 12 failures. Receipts:
`/tmp/algo-continuum-cleanup.VJ38qP/goal-source-final-focused.xml` and
`goal-source-final-full.xml`. These results do not make full local CI green.

**Prevention/limits:** Test protocol framing, adverse ordering and cancellation,
not just successful JSON examples. Cached readiness is not inference, permission
or verification. Pending/abstained work is not provider failure, and cancellation
cannot undo remote requests already sent. Retain original failed receipts and
remaining local CI defects; do not claim release readiness. See
[goal report](runtime-reliability-goal.md). No normal settings/grant/launcher change,
commit, push, tag, release or retired-memory fallback.

## 2026-10-08: Valid Routing Abstention Is Not A Broken Brain

**Symptom/cause:** `route_requires_main_model` hid the failed quality check and
disabled later checkpoints. The supplied Jev preference 0.70 missed 0.80 while
fit 0.84 and margin 0.49 passed. Valid coordinator judgment was conflated with
an unanswered original question. One Choice also requested references, mixing
bounded selection with open-ended generation. Pinned earlier demos did not
exercise the full candidate set.

**Research/repair:** Official TypeSafe composability, confidence, fan-out and
jaggedness guidance informed atomic questions, explicit code-owned assessment,
validated abstention and evidence-driven follow-up. Keep thresholds/router
privacy unchanged; expose rejected metrics and retain typed routing advice
without original answers or silent specialist dispatch. Reject forged/stale
deferrals and duplicate evidence; retain denied/error stops. Batch relevance
Noul separately when excerpts exist. No third-party brain/tape/memory installed.

**Verification:** Exact supplied distribution replay, request-change/forgery,
duplicate evidence and authority regressions passed in 354 focused tests.
Ruff/whitespace/three-file mypy passed. Real unpinned Kimi/Jev review validated
both checkpoints with unchanged fixture (11,131.928 ms); a separately labelled
replay continued through deferrals (6,981.978 ms). Full Python: 7,300 passed,
41 skipped, 12 same failures. See [research](jev-brain-runtime-research-20261008.md).

**Prevention/limits:** Separate inference completion, route acceptance, original
answer validation and world verification. Do not tune to one example, adopt raw
tapes or repeat until agreement. Main AI remains thinker; code remains authority.
Synthetic trials are not calibration/offline/release proof; current permissions,
data boundaries and source-bound release gates remain unchanged.

## 2026-10-08: Deleted Roots, Generation-Bound Lookup And Extreme Vector Math

**Symptoms/confirmed causes:** An absent entire source root was omitted from
freshness checks, leaving cached snippets searchable. A warmed ID lookup skipped
`load_index`, so changed generations/new records remained invisible. The dormant
NumPy helper cast to float32 before scaling, rejecting valid extreme vectors.

**Repair:** Include absent configured roots, compare recorded root descriptors,
and drop records when all known roots are removed. Bind direct lookup to the
normally checked snapshot, protect publication, retain a local map reference and
clear it on reconfiguration. Scale historical vectors in float64 before float32
normalization; no retired embedding provider/call path is restored.

**Verification:** Isolated before-fix reproductions and new delete/rename/config,
snapshot/concurrency and 1e-300..1e300 regressions. 568 focused tests, Ruff,
whitespace and two-file mypy passed. Full Python: 7,296 passed, 41 skipped, the
same 12 failures. A first check caught a missing lock import; repaired before
qualification. See [the source-bound report](harness-review-followup-20261008.md).

**Prevention/limits:** A missing managed root is evidence, not a reason to skip
freshness checks. A secondary lookup must bind to the checked primary snapshot.
Scale before narrowing numeric precision. Preserve freshness TTL, source/denial
guards and scope assertions; historical math does not imply a live memory route.
The separate review tree is unchanged; no public delivery/release claimed.

## 2026-10-08: Static Review Findings And Request Policy Versus Provider Health

**Symptoms/confirmed causes:** The pasted review called online routing unavailable
without its actual error trace. A local-only online Jev request produces a policy
refusal, not a health test. Reproductions confirmed per-thread timeout multiplication,
post-return TeamResult mutation and silent unfinished members; TokenBucket accepted
negative requests and could wait forever above capacity. FlowExecutor also marked
a failed node successful when there were no failing evaluations.

**Repair:** Keep local-only restrictions and attach explicit policy/health/recovery
metadata through automatic checkpoints. Use one monotonic team deadline and a
closed publication boundary, unfinished-member errors and daemon workers. Validate
finite bucket parameters/requests and lock refill/debit without sleeping under the
lock. Flow success requires successful node traces; unsupported kinds fail. Clean
source mojibake and document unsandboxed trusted flow code/import initializers.

**Verification:** Before-fix probes showed mutable returned dictionaries, missing
timeouts, manufactured tokens and false flow success. 294 focused tests, repository
Ruff, whitespace checks and five-file mypy passed. A fresh actual Kimi main-loop
review received automatic Jev task/evidence judgments and preserved the fixture.
Full Python: 7,254 passed, 41 skipped, the same 12 known failures. See the
[source-bound report](review-followup-20261008.md).

**Prevention/limits:** Freeze publication, not just waiting; daemonization does not
cancel callbacks or their side effects. Validate impossible numeric requests before
sleeping; do not let passing evaluations mask failed execution. Distinguish policy,
approval and health errors without loosening privacy. Original session cause needs
its trace. Flow provenance is not proved hostile; no sandbox/import-free audit,
release qualification, hosted CI or public delivery is claimed. Jev advised the
bounded repair choice; executable checks retained verification authority.

**Later root-cause follow-up:** The provided checkpoint confirmed a local-only
policy refusal. The automatic detector was matching words anywhere in the task,
so a pasted report discussing local-only/offline policy became a new restriction.
The prior diagnostic repair did not correct that inference. Locality now honors
configured privacy and explicit task directives while excluding topic mentions
and quoted/fenced examples; normal runtime grants still authorize remote calls.
26 new regressions and 341 focused tests pass. A deliberate policy-mention task
reached Jev automatically in the real Kimi loop (11,694.859 ms total), preserving
the fixture. Full Python: 7,280 passed, 41 skipped, the same 12 failures. Never
use a keyword anywhere in supplied evidence as a new permission/privacy directive;
record the request constraint's basis. This is bounded parsing and demonstrated
recovery, not universal language understanding or offline provider qualification.

**Subsequent actual trace:** Automatic checks were skipped for `Do a revei...`
because the action-keyword gate did not recognize the typo. The later manual call
explicitly used `local_only=True`; its refusal was not an outage. Remove the exact
keyword gate for configured ordinary tasks, retain small-talk/command/opt-out and
authority ceilings, and classify the reported review for evidence follow-up.
The exact wording now reaches Jev twice in the actual Kimi loop (6,823.120 ms),
with unchanged fixture bytes. Do not patch one spelling as the entire solution
or silently change a model's explicitly local-only call to remote. Core checks
must use canonical dispatch; unapproved calls remain denied.

## 2026-10-08: Retire Embedding And Lab Paths Without Weakening Continuum

**Symptoms/causes:** Native Continuum was selected, but the CLI still initialized
embedding infrastructure and advertised Lab/Intuition/vector routes. The exact-file
catalog watermark watched its parent directory, so unrelated generated state could
invalidate it. Non-object cache rows survived normalization and could crash readers.

**Repair:** Remove main and Agent Block vector recall/injection; use lexical
reference search. Remove retired model tools, commands and authority policies;
keep rejection-only compatibility and historical protected-root denials. Drop
retired reference-provider fields from normal serialization, replace current Lab
instructions with a retirement notice, retain historical utilities/data, and
convert old positive tests into refusal/no-IO checks. Normalize malformed rows
and track actual exact-file source changes without unrelated directory writes.

**Verification:** 564 focused tests and a separate 190-test pipeline/documentation
run passed. Repository Ruff, whitespace checks and four-file scoped mypy passed.
Live launcher Continuum doctor/context succeeded; registry is ready (80 tools,
96 slashes). The live synthetic automatic Jev review completed without embedding
startup. The latest full run has 7,220 passes, 41 skips and 12 failures, not a
qualified release. See [the repair receipt](continuum-reference-retirement.md).

**Prevention/limits:** Retirement covers discovery and docs as well as execution.
Do not restore vector calls to satisfy obsolete tests, erase historical stores,
or remove denial/provenance/cancellation assertions. Jev's migration triage
confirmed preserving snapshot tests; other low-confidence answers stayed leads.
Native operation-count drift, stale qualification receipts, slash/scorecard and
logo gaps remain. Existing processes need restart; no push/tag/public release.

## 2026-10-08: Jev Coordination, Reasoning Checkpoints And Offline Evidence

**Issue/cause:** Selecting a decision backend did not create a coordinator. The
main model could omit the deferred tool; Clef-flash's normalized name missed its
intent gate. Provider selection, useful catalog recommendations and actual action
verification were separate operations. Early routing wording misread evidence
omitted for privacy as evidence missing from the answering task. A synthetic
preapproval used a monotonic timestamp against the runtime's wall-clock grants.

**Repair:** Add default Jev coordination over deterministic compatible/available
providers, typed route/fit judgments and explicit uncertainty policy. Offer
source-bound kernel/algorithm references without importing custom implementations
or promoting proposed status. Expose checkpoints in main and allowed Agent Block
loops while retaining the main thinking model and existing authority. Only
observed offline status permits local coordinator substitution; auth/service
errors and ambiguous connectivity do not. Fix fixture grant clock, denial-result
parsing and discovery budget/alias regressions. Saved owner coordinator/default
is Jev; non-decision configuration hash is unchanged.

**Verification:** Focused adapter/catalog/coordinator/Agent Block/discovery suites
passed 247 tests. Scoped Ruff and five-file mypy checks passed. Real main-loop
synthetic trial: Jev chose Clef-flash at probability .98/fit .92; router 517.735 ms,
answer 5137.451 ms, whole agent 43564.645 ms, subsequent authorized read matched
the expected hash. Online eight-question fixture matched all expected answers.
The final fresh-source repeat also passed: router 560.226 ms, answer 5209.353 ms,
whole agent 36045.115 ms. Agent trials used an explicit fixture task pin; they
prove consumption/fit, not a neutral comparison of provider quality.
Offline trials retained uncertain votes and did not dispatch; simulated offline
is not a physical network outage. Final full local suite: 7,186 passed, 41 skipped,
13 failed in 146.23 s. Remaining failures are the Continuum operation registry,
qualification environment/source artifacts, slash catalog, scorecard and seven
logo tests. These match the prior categories; do not infer an all-green release.

**Prevention/limits:** Bind tests to a stable source snapshot. Catalog wiring
disappeared during this pass; the cause is unknown, was reconciled without
discarding unrelated edits, and the final check records source hashes. Never
weaken thresholds to produce a successful demo, infer offline from a provider
error, or treat a model vote as truth/permission. Offline coordinator reliability,
kernel workload quality and production calibration remain unqualified. Normal
approval policy and the main model were not changed; no commit/push/tag/hosted CI.

### Automatic Review Follow-up

The main model still omitted the optional decision tool in a real review.
`TaskCheckpoints` now dispatches bounded task and read-only evidence checks before
dependent main-model requests. Preapproved calls may use a worker; approvals
stay on the main thread and live revocable grants remain authoritative. No raw
thinking or bulk memory is uploaded, no denied call is retried through another
route, and signed contracts receive no unbudgeted call.

The first worker snapshot tried to assign a derived property and failed before
inference; it now sets the real approval controls. Focused revocation and denied
call checks pass. A fresh public synthetic review used Jev automatically:
1,257.945 ms task, 1,086.898 ms evidence, 8,903.654 ms whole Kimi loop. Source was
read and its logic defect reported, not repaired. The fixture stayed unchanged.
This is working runtime consumption, not calibration or exhaustive review.

## 2026-10-07: Native Decision Providers And Actual Agent Consumption

**Issue and cause:** Existing Jev contract tools did not provide one runtime
decision interface for the requested local models. SDK 0.6.2 converted a union
state annotation into an invalid comma-separated schema type and discarded
nested property constraints. A live main-agent trial then sent malformed question
criteria. Decider's native extra uncertainty fields were initially rejected by
the shared strict validator; CLM's stock CLI could silently truncate encoder text.

**Repair:** Add native Jev, Ollama System One, CLM and Decider adapters behind a
reviewed provider interface; register model-callable tools through normal
dispatch/authority and both conversational loops. Use an explicit SDK-compatible
schema with concrete primitive examples and safe validation guidance. Preserve
Jev option order and credential handling; validate/retain Decider's native extras;
run pinned CLM tokenizer admission before its existing local inference. Enforce
local-only primary/fallback restrictions, absolute response deadlines, explicit
routing and focused locked configuration updates. Images remain disabled.

**Verification:** The original focused baseline passed 94 tests. New adapter,
schema, privacy, configuration, authority and completion regressions pass; the
actual main loop requested Clef-flash, consumed the validated Choice in a later
round, performed an authorized read and checked the observed result. The same
eight-question live fixture was run across all six providers; CLM's six misses
remain recorded. First failed agent/Decider receipts are retained. Source/import
checks confirm the editable launcher loads this implementation; no default model,
decision default, unrelated saved setting, permission gate or private catalog
was changed. Complete-suite results and source-specific limits are recorded in
the private qualification receipt rather than inferred from older reports.

**Prevention and limits:** Test the real SDK wire schema and actual agent
consumption, not just direct adapter calls. Native response types and confidence
meanings need adapter-specific treatment. Do not turn a model vote into action
authority or completion evidence, silently truncate input/output, or equate a
download/loaded model with successful inference. Small development fixtures do
not establish provider calibration or production reliability. Tev1's installed
and upstream weight-license metadata disagree; redistribution remains unqualified.
Existing source-bound release artifacts do not qualify this changed runtime.

Record verified repairs here before closing the associated task. Update an
existing incident instead of duplicating it. Each entry needs an observed issue,
confirmed cause (or an explicit unknown), repair, verification, prevention, and
remaining limits. These are dated receipts, not proof of future runtime state.
The [changelog](../CHANGELOG.md) and [release history](henry-release-0.19.1.md)
retain the earlier reliability, model-discovery, Echo, Windows, and browser
qualification repairs; this log adds the verified release-closeout lessons.

## 2026-09-13: Pre-PyPI Snapshot Expiry Misread As Asset Digest Mismatch

**Issue:** Protected publisher run
[34793549112](https://github.com/Seabass-up/Algo-cli/actions/runs/34793549112)
failed at `Recheck and revoke policy authority immediately before PyPI` with
opaque exit 2 / `release_pre_pypi_authority`. The failure was read as a draft
asset digest+size mismatch. PyPI `algo-cli-runtime/0.19.2` and `algo-cli/0.19.2`
stayed 404.

**Cause:** The before-pypi snapshot was captured at `2026-09-14T00:54:10Z` and
the publish job's `release-authority` approval plus setup reached the freshness
check at `2026-09-14T00:56:30Z` (140s). The 120-second window failed first. All
17 draft assets matched retained local bytes: GitHub `digest` is
`sha256:` plus lowercase hex and compared equal to local SHA-256, including
sizes. The asset compare never ran. v0.19.1 Draft and immutable Latest
`v0.19.1.post1` were not touched.

**Repair:** Keep the 120-second snapshot bound and the digest+size equality
check. Report `release_draft_snapshot_expired` with age when the snapshot is
stale, and name the exact local/remote digest+size pairs when those differ.
Do not recapture, widen the window, or upload.

**Verification:** Live draft 388084902, same-run snapshot, and retained
`oliver-verified-release-assets-34793549112-1` compared equal for every asset.
Focused authority tests cover 119s pass, 121s/140s expiry, and named digest
mismatches.

**Prevention:** Read the snapshot age before assuming a digest mismatch. A retry
must be a new `workflow_dispatch` attempt 1. Approve the publish job's
`release-authority` environment (URL `https://pypi.org/p/algo-cli-runtime`)
within 120 seconds of `draft-publish-capture` completing. Do not re-run the
failed attempt.

## 2026-09-10: Public Release And Upgrade Recovery

**Issue:** Source development had advanced while `algo-cli update` still saw
published `0.18.0`. The immutable `0.19.1` candidate subsequently failed the
public-package boundary.

**Cause:** Repository progress is not an indexed release. The candidate's public
metadata also contained a direct Git dependency that PyPI would not accept.

**Repair:** Prepare and qualify the packaging-compatible `0.19.1.post1`
successor. Keep Echo Veil's exact source pin in the development/qualification
dependency group without emitting a direct URL in public dependency metadata.
Retain the old immutable tags rather than moving or repackaging them.

**Verification:** Source `09428d131cbd11fa76268cb17e394368dc3f6934` passed its
declared delivery gates. Protected publication run
[34474096803](https://github.com/Seabass-up/Algo-cli/actions/runs/34474096803)
completed, and live public GitHub/PyPI checks confirmed `0.19.1.post1`, 17 explicit
GitHub assets, non-yanked distributions, and matching sizes and SHA-256 digests.
The session's isolated public clean install and real `0.18.0` update preserved
11 synthetic state files' bytes, modes, and modification times, with SQLite
integrity and repeat-update checks passing. Exact release identities and hashes
are retained in [the release receipt](henry-release-0.19.1.md#publication-receipt---2026-09-10).

**Prevention:** Qualify package metadata before tagging; then test the actual
public updater and state preservation. Keep prepared, qualified, uploaded,
indexed, published, immutable, and upgradeable states separate.

## 2026-09-10: Skipped Workflow Branches And Stale Publisher Code

**Issue:** Release recovery stalled after intentionally skipped jobs. Later,
public registry preflight used an older parser despite a corrected workflow.

**Cause:** GitHub's implicit dependency-success condition suppressed downstream
jobs after a valid alternative branch was skipped. A separate checkout selected
immutable source code where current publisher authority code was required.

**Repair:** Explicitly recognize only the permitted predecessor result
combinations and retain cancellation handling. Run registry/policy verification
from protected publisher code while keeping package bytes and source evidence
bound to the immutable source revision.

**Verification:** Focused workflow tests and exact-revision hosted qualification
preceded successful protected publication from publisher
`ab9025c2d14743720f209600032b6537574e0ae0`. The failed runs remain failed.

**Prevention:** Test fresh-publication, exact-state recovery, intentional skip,
failure, and cancellation paths separately. Record source and publisher SHAs;
neither identity can silently substitute for the other.

## 2026-09-10: PyPI Visibility Race

**Issue:** Run `34473404830` uploaded successfully and immediately failed with
`release_pypi_missing`. Both exact public files became visible shortly afterward.

**Cause:** Upload acceptance and public index visibility are separate events.

**Repair:** A fresh protected run revalidated exact public bytes and safely
skipped duplicate upload. The local follow-up adds up to six post-upload
observations, retrying only absent or partial-but-exact file sets. Backoff is
`1, 2, 4, 8, 15` seconds: 30 seconds of scheduled sleep plus request time, not
a 30-second wall-clock deadline. Each HTTP operation retains its 20-second
socket timeout; the workflow retains a five-minute outer limit.

**Verification:** Regression tests cover absence-to-partial-to-exact convergence,
bounded exhaustion, conflicts, invalid retry mode, and placement only in the
post-upload verifier. Preflight remains one-shot. The recovery run is publicly
complete; the new retry implementation is a local follow-up, not part of the
immutable `0.19.1.post1` package.

**Prevention:** Retry an explicitly classified transient state, never arbitrary
exceptions. Stop immediately on identity, file, digest, size, type, yank, JSON,
transport, or TLS failures. Expiration does not justify rewriting artifacts or
weakening release gates.

## 2026-09-10: Malformed Registry Responses

**Issue:** A digest map containing only `md5` escaped schema validation and raised
`KeyError`. An empty HTTP 200 response was retried as if it were a missing version.

**Cause:** A strict-subset comparison did not require the `sha256` key. The HTTP
adapter also confused malformed successful content with its HTTP 404 sentinel.

**Repair:** Require `sha256` explicitly before indexing it. Reject empty HTTP 200
content with `release_pypi_json`; reserve absence for actual HTTP 404 responses.
Explicitly close HTTP-error responses as well as successful response streams.

**Verification:** Both defects reproduced before repair. Three focused tests
passed afterward, including the real HTTP adapter's 404-to-partial-to-exact path
and response closure. The combined release-authority and daemon suites passed
all 250 tests. The final full-suite result is recorded below.

**Prevention:** Test malformed required fields with unrelated extra keys. Exercise
the transport adapter as well as injected state-machine fixtures. A closed error
must remain a diagnostic rejection, not a traceback or a retry candidate.

## 2026-09-10: Published Version With Candidate Wording

**Issue:** README and release headings still described an unpublished candidate
after `0.19.1.post1` was public.

**Cause:** Executable version and artifact checks did not establish that the
packaged long description reflected the completed publication state.

**Repair:** Correct source README/changelog/release notes and add the dated
publication receipt. Preserve prior failures as historical evidence.

**Verification:** Re-read live GitHub and PyPI state before editing. Confirmed
non-draft, non-prerelease, immutable GitHub state and matching public files.

**Prevention:** Review public-facing metadata before building. Source documentation
changes do not rewrite an already-published wheel, sdist, or PyPI description;
these wording corrections require a future qualified package release.

## 2026-09-10: Daemon Stopped Since August 19

**Issue:** The current CLI reported that the daemon was not running.

**Confirmed evidence:** The retained local log records SIGTERM on August 19,
followed by successful connection drain and a clean shutdown. The sender of that
signal is unknown. This is not evidence of a crash or an Echo credential failure.
No Algo launchd agent was installed. The Phase 1 daemon does not auto-start,
auto-route normal CLI work, or run background refresh workers.

**Repair:** Start the installed `0.19.1.post1` daemon using `algo-cli daemon start`.
No daemon source change, permission relaxation, credential reset, or Echo-policy
change was needed.

**Verification:** The detached process survived the launcher exit. Status reported
ready, protocol 1, and the installed application version; `health_check` returned
true and an owner-socket `ping` returned `pong`. The daemon regression suite also
passed with the release-authority tests. `workers_running=0` is consistent with
the implemented Phase 1 scope, not proof that background refresh is active.
Repeat-start reported the same running instance, and a later status check showed
that instance still healthy after more than ten minutes.

**Prevention and limits:** Check live status, process identity, shutdown logs,
service registration, and the implemented contract before blaming an old error.
A successful restart is not persistent self-recovery. Automatic login/reboot
restart remains unconfigured and requires a separately scoped lifecycle change.
Normal Algo CLI work remains in-process independently of this optional daemon.

## 2026-09-10: Qualification Environment And Evidence Currency

**Issue:** The first full local run returned 25 failures, 6,007 passes, and 41
skips. The release/daemon-focused suite had passed, so that narrower result was
not sufficient evidence for the full harness.

**Cause:** Twenty-four failures traced to the missing pinned Echo dependency in
this review worktree. One rejected an M8 report whose source digest belonged to
the previous tree. The old dev-extra setup instructions did not describe the
full qualification environment. After M8 regeneration, M9 correctly rejected
the old ledger binding with `m9_audit_local_digest` until it was refreshed too.

**Repair:** Sync the workflow's frozen non-editable environment with `dev`,
`supply-chain`, and the `echo-veil` dependency group. Verify the exact pinned
source and installed RECORD, and installed-source parity. Run the real M8
qualification, append its measured digest and limits to the evidence ledger,
and regenerate M9 through its auditor. Update `AGENTS.md` and the release skill
with this setup and ordering. No test assertions, thresholds, or skips changed.

**Verification:**

- `ALGO_TEST_REQUIRE_RIPGREP=1 .venv/bin/pytest -o addopts= -q --tb=short tests`:
  6,032 passed, 41 skipped, 98.53 seconds.
- `ruff check algo_cli tests scripts`: passed.
- `henry_echo_veil_dependency_audit.py`: passed at pinned Echo source
  `cbee525687ac03c830d4b6632ff1d044b4b838fc`.
- `oliver_installed_source_parity.py`: passed, with no missing or divergent files.
- `henry_m8_qualification.py`: nine local metrics passed, five external-browser
  metrics still blocked, zero failed; public-claim eligibility remains false.
- `arthur_m9_completion_audit.py --verify-report
  hardening/ada-m9-completion-audit.json --expect-blocked --quiet`: passed its
  evidence-currency check while retaining the broader blocked status.
- `david_hardening_gate.py`, `nathan_agent_runtime_qualification.py --quiet`,
  `check_public_release.py`, and `check_release_version.py`: passed.
- The updated release-upgrade skill passed its structural validator.

**Prevention and limits:** Audit the declared environment before the full suite;
classify actual failures instead of treating cache history as current evidence.
Recompute source-bound reports after a change using their runners. Local passes
do not qualify a new hosted release, native platform, or external-browser matrix.
The follow-up remains separate from the published immutable package.

**Follow-up invocation check:** A later full run using
`.venv/bin/python -m pytest` from this non-editable checkout produced 40 protected
search failures, 6,010 passes, and 41 skips. The parent imported source files,
while `python -I` workers imported site-packages; the unchanged runtime-root
identity check correctly rejected the mismatch. Both import paths were observed
directly. Using the workflow's `.venv/bin/pytest` entrypoint passed all 55
applicable protected-search tests, with one native-Windows skip. Do not relax
the worker guard or inject PYTHONPATH to make mixed-runtime tests pass. Match
the installed qualification entrypoint as well as the dependency set.

## 2026-09-10: Upgrade Fixture Resolved The Public Package

**Issue:** All three installed-wheel jobs in
[CI run 34484392811](https://github.com/Seabass-up/Algo-cli/actions/runs/34484392811)
failed the pipx/uv baseline check before reaching Algo's updater. The local
reproducer installed public `0.19.1.post1` instead of the required `0.18.0`.

**Cause:** The fixture used `UV_NO_INDEX`, which uv 0.11.26 does not support.
uv also does not inherit pip's index controls. A local find-links directory alone
did not exclude PyPI. Publication of a newer version exposed this dependency on
public registry state. A separate receipt defect initialized
`published_updater_exercised=true` before any updater call had run.

**Repair:** Use the supported `UV_OFFLINE=true` control with a new isolated
cache for each run. Keep pip's own no-index setting and use an escaped file URI
for both installers' wheelhouse location. Verify fresh-process package and
metadata locations, then compare every original wheel payload file except the
installer-rewritten RECORD. Cover both `algo_cli` and the shipped `ollama_cli`
compatibility package; reject mismatches, missing files, unexpected package
payloads, and links. Record verified file counts after each successful phase.
Set the updater-exercised flag only after its command completes successfully.

**Verification:** The original baseline failure was reproduced locally with the
exact CI candidate. After repair, local macOS runs passed for pip, pipx/pip,
pipx/uv, and uv tool: 251 baseline files and 329 candidate files matched, including
after repeat update. All 11 synthetic state files retained bytes, modes, and
modification times, with SQLite integrity checked. The candidate wheel SHA-256
was `a6058046d23786287875f2eb4f91ed1b3cdc3899f4e20c67f2c9a4d9a3ff7ead`,
distinct from the same-version public wheel's
`3aca3f8ec689f98b6572ff1fcd5474de3984b4f1b9b4c6b9ef47c45e48f88678`.
The false updater-execution claim also failed its regression before repair.
The focused install/upgrade suite passed 43 tests afterward. The correctly
invoked full installed suite passed 6,050 tests with 41 existing skips in 88.73
seconds; lint, pinned Echo audit, installed-source parity, hardening gate, and
M9 evidence-currency verification also passed. Local receipts are
under `/private/tmp/algo-cli-pipx-baseline.S5QzkC/`; hosted qualification of the
corrected revision is still pending.

**Prevention and limits:** Check the pinned installer's actual supported controls
and test all manager/backend combinations. Do not assume pip-compatible command
syntax implies compatible environment variables. A version-only assertion can
accept different builds; bind installed payloads to the candidate, not an
installed RECORD or the public version label. Initialize execution claims false
and advance them only on observed outcomes. These are delivery-fixture changes,
not a repair to the user's normal updater or a new release. Local synthetic-state
tests do not qualify native Windows or real OS keychain preservation. See the
[uv environment reference](https://docs.astral.sh/uv/reference/environment/#uv_offline)
and [pip compatibility notes](https://docs.astral.sh/uv/pip/compatibility/#configuration-files-and-environment-variables).

## 2026-09-10: Standalone uv pip Install Was Misclassified as pip

**Issue:** `algo-cli update` failed with exit 1 because the running virtual
environment had no `pip` module. The affected installation was
`algo-cli-runtime 0.19.1.post1` under a regular virtual environment created by
`uv pip`, rather than a `uv tool` environment.

**Cause:** Manager inference only recognized pipx and `uv tool` directory
layouts and otherwise selected `python -m pip`. It ignored the installed
distribution's `INSTALLER=uv` metadata, so a valid pip-free `uv pip`
installation was assigned to the wrong updater. The first repair also treated
every remaining `INSTALLER=uv` environment as standalone, which would have
misclassified a `uv tool` installation under a custom configured tool directory.

**Repair:** The current Mac installation received a one-time pip bootstrap via
`uv pip`, after which its published updater completed successfully and reported
the installed `0.19.1.post1` version. Unreleased source now distinguishes
standalone `uv pip` from `uv tool`, emits a fixed `uv pip install --python`
command, and stops with an explicit error if the owning `uv` binary is absent.
Path-owned pipx and standard `uv tool` environments continue to take precedence
over installer metadata. For custom layouts, detection reads `UV_TOOL_DIR` or
queries `uv tool dir` with a fixed, bounded command before selecting standalone
`uv pip`. The cross-platform package smoke matrix now includes a
pip-free standalone `uv pip` environment and records that older packages need
an owning-manager bootstrap before the repaired updater is installed.

**Verification:** The pre-repair focused suite produced 11 expected failures.
After the source repair, `tests/test_updater.py` and
`tests/test_oliver_smoke_upgrade.py` passed 71 tests. A live source probe against
the affected interpreter selected `uv-pip` and emitted the expected absolute
interpreter command. The normal `algo-cli update` launcher then completed with
exit 0 and reported `v0.19.1.post1`. All five macOS upgrade paths passed against
the candidate wheel, preserving 11 synthetic state files and matching 251
baseline plus 329 candidate wheel files. The full non-editable suite collected
6,100 tests and completed successfully with existing platform skips. Its first
coverage run met the 57 percent floor at 67.37 percent and exposed a stale M9
artifact; M8, Nathan, the evidence ledger, and M9 were refreshed, the exact M9
regression passed, and the clean full-suite rerun passed. Ruff, focused mypy,
compile, public-source, version, dependency, parity, hardening, and M9 gates
passed. Hosted macOS/Linux/Windows qualification remains pending; this source
repair is not yet published.

**Prevention and limits:** Installation ownership is not determined by virtual
environment path alone. Check both manager-specific paths and distribution
installer metadata, including the package manager's configured ownership root,
and qualify every supported install topology without assuming pip is bundled.
A source fix cannot repair an already installed older updater until an
owning-manager command or equivalent one-time bootstrap gets the corrected
package onto that environment.

## 2026-09-10: Non-Editable Test Run Could Not Import Qualification Scripts

**Issue:** The workflow-equivalent non-editable pytest invocation stopped during
collection because tests importing `scripts` could not resolve that namespace.

**Cause:** A pytest console entry point starts with its virtual-environment bin
directory on `sys.path`. The repository root was not otherwise available in the
fresh non-editable environment. Adding it at the front would have caused parent
tests to import source `algo_cli` while isolated workers imported the installed
copy, violating the runtime-root identity check.

**Repair:** The shared test bootstrap appends, rather than prepends, the checkout
root. Qualification scripts become importable while installed packages retain
precedence.

**Verification:** The workflow-equivalent focused suite passed 71 tests after
the change. The full non-editable suite collected 6,100 tests and completed
successfully with existing platform skips. The refreshed M8 focused adversarial
cell passed, and installed-source parity reported no missing, divergent, or
unexpected Python files. Hosted CI remains required for native Windows and
Linux confirmation.

**Prevention:** Reproduce CI with a fresh non-editable environment and preserve
module precedence when exposing repository-only test utilities. Do not use a
front-loaded `PYTHONPATH` to hide an installed/source runtime mismatch.

## 2026-09-13: Refresh Boron Chrome Security Pin and Coupled Fixtures

**Issue and cause:** The source still pinned Chrome `151.0.7922.108` after the
user verified Linux stable `153.0.8010.36`. Initial pin-refresh tests exposed
coupled fixtures: browser major 151 failed hosted validation, and an older
wrong-version fixture triggered feed regression before the intended lag check.

**Repair:** Updated build/qualifier versions, release milliseconds, Dockerfile
package URL/checksum/labels, SBOM package identity, fixtures, and current-pin
docs. Used `153.0.8010.37` for the newer-but-stale release case and major 153
for hosted evidence. Preserved the 72-hour limit, lag checks, and isolation
fixtures including `151.0.7922.34`.

**Verification:** `shasum -a 256` on the supplied local Debian package matched
`9bb44e33031c2f2857cf36b4343051a12f93058e4b781e3c76313df87f6c8d32`.
`uv run pytest tests/test_boron_browser_images.py tests/test_boron_browser_isolation.py tests/test_henry_boron_hosted_qualification.py -q`
passed with 435 passed and 1 skipped after correcting the fixtures.
`git diff --check` passed. The parser test verified the supplied serving time
maps to `1_788_902_443_154` using the build script's millisecond semantics.

**Prevention and limits:** Refresh the complete package identity and coupled
release/major fixtures together; keep negative cases on their intended rejection
path. This is local source validation using user-supplied live release evidence,
not a hosted image build, qualification, publication, or deployment. The durable
prevention lesson is in the global `wiki-general/lessons-learned/cross-cutting.md`.

## 2026-09-13: New Release Could Not Use Fixed Prior Draft Identity

**Issue:** The protected draft-capture child could authorize only the historical
`v0.19.1.post1` tag, source revision, release ID, and distribution filenames, so
it could not capture a newly created `v0.19.2` draft. Review then found that the
first generalization incorrectly required the immutable release source to equal
the current publisher SHA, blocking exact-asset recovery after `main` advanced.

**Cause:** The least-privilege recovery path correctly fixed the prior release's
identity, but GitHub assigns each new draft a new numeric release ID. Carrying
that old ID into the next release made the otherwise reusable publisher reject
the new draft. A release's tagged source and a later protected-main recovery
publisher are also distinct identities and must not be collapsed.

**Repair:** Bind capture to exact tag `v0.19.2`; bind the publisher to the
protected-main workflow SHA; and preserve the release's exact lowercase commit
target as its source. Derive the numeric release ID from exactly one matching
row in the bounded release listing, require a positive non-boolean integer, and
allow only that detail endpoint and the validated asset endpoints. The read-only
validator repeats the tag, separate source and publisher SHAs, listing, release
ID, receipt-age, and endpoint bindings before authority resolves the tag.

**Verification:** The complete release-authority focused group passed after a
frozen non-editable environment refresh, covering dynamic release IDs, missing,
ambiguous, truncated, and drifted listings, malformed identities, credential-free
signed-asset redirects, exact filenames and digests, source binding, native
version mapping, updater smoke fixtures, and a later-main recovery publisher
with an unchanged tagged source. `git diff --check` also passed.

**Prevention and limits:** A fixed recovery identity is not a reusable release
identity. For each release, keep the tag allowlist exact and derive only the
server-assigned ID from a unique bounded observation. Keep tagged source and
current publisher separate, require both to be exact commit SHAs, and prove the
ancestor and CI relationships before recovery. This is a tested local repair
and prepared `0.19.2` candidate; hosted qualification and public publication
are still required before calling it released or upgradeable.

## 2026-09-16 - User-Only YOLO Activation and Preapproval Isolation

**Component and symptom:** Session modes, runtime grants, and B51 permissions.
The research wiring spec could not edit the runtime, and assumed a live editable
install. `/mode yolo` was absent. The active command actually imports a
non-editable `0.19.1.post1` release environment. B51's helper replaced explicitly
empty tool/spawn sets with default permissions. Team delegation deep-copied
runtime Config attributes, including authority locks once preflight ran.

**Confirmed cause:** Posture enums had no YOLO entry; compatibility capability
tiers are not grants. Empty and omitted allowlists used the same truthiness
test. A first implementation allowed copied or delegated configurations to
reuse a parent's prepared preapproval, which the new transition tests exposed.

**Repair:** Add explicit interactive user activation bound to its Config owner
and workspace, exclude activation from saves/copies, suppress it during agent
execution, and issue distinguishable one-use preapprovals rejected outside the
owner's active mode. Preserve action-time approval, safe mode, Echo Veil,
workspace restrictions, and completion verification. Deny credential actions
and sensitive typed paths in YOLO. Copy declared Config fields for specialists
and explicitly preserve their review mode/channel. Preserve empty B51 sets
using `None` for omitted defaults. Ship a bounded posture resource and a
discoverable skill; correct B51's wildcard and enforcement claims.

**Verification:** The 18 new boundary tests and the 224-test focused runtime
group passed. Repository-wide Ruff passed; mypy passed for 11 affected source
files. Frozen non-editable installation passed installed-source parity and
the pinned Echo dependency audit. Build of the source archive and wheel from
that archive succeeded, and Twine accepted both. The isolated installed-package
smoke exercised `/mode yolo`, `/mode status`, system-prompt injection, restart
and tool-entry denial, `/harness refresh`, `/harness status`, skill search/read,
and mode exit without changing the user's config.
The final `ALGO_TEST_REQUIRE_RIPGREP=1 .venv/bin/pytest tests
--junitxml=/tmp/algo-yolo-final-suite.xml` run passed 6,097 tests with 41 skips
and no failures (111.77 seconds), including current evidence checks.
The Nathan runtime receipt passed 17/17 correctness probes and every gate;
the regenerated M8 receipt passed 9 local metrics with 5 external metrics
blocked and none failed. M9 accepted the fresh ledger bindings with
`--expect-blocked`; no external requirement was marked complete.

**Prevention and limits:** A prompt or wildcard cannot grant authority. Check
the installed import, test transitions using already-prepared grants, and
distinguish omitted permissions from explicit denial. Record measured benefit
separately from boundary correctness. At this initial YOLO qualification stage
the repair was local to the worktree and the ordinary PATH command had not been
replaced. Hosted platforms have not been qualified, and no YOLO performance or
provider-quality gain has been measured.
The isolated harness smoke used keyword retrieval with embeddings pending.

**Backend correction (2026-09-16):** The handoff incorrectly described Echo
Veil as the current host's memory backend. Live config has
`echo_veil_enabled=false` and `echo_veil_protection=optional`. The installed
D-57 skill and `~/.local/bin/d057-algo-cli` provide a CLI/skill bridge;
`d057-algo-cli doctor` passed store verification at sequence 39 with the key
and tip anchor in Keychain. Echo compatibility tests do not establish the
active host backend. No config, memory store, or launcher was changed.
The saved config currently lacks the D-57 attachment fields, and the installed
Config declares none; its dataclass-only save cannot preserve those undeclared
fields. The specific event that removed them is unknown. Built-in memory
routing to D-57 remains unverified; the healthy bridge alone does not prove it.
Before further runtime changes, qualify the selected D-57 path rather than
re-enabling Echo or inferring integration from a skill, shim, or static label.

**Follow-up repair:** Declare and persist explicit D-57 settings and route
Config/tool/slash memory writes, native `/memories`, and prompt recall through
the existing shared CLI. Reject competing authority selection, invalid flags,
unverified projections, backend failure, and legacy catalog mutation without
fallback. Serialize Algo snapshot updates, verify readback, and never retry an
uncertain append automatically. Keep old memory files untouched and do not
silently migrate or inject them. Suppress plaintext Intuition and alternate
continuity writes; retain action-time authority policies and child isolation.
The build is labeled `0.19.2+local.d057.yolo.20260916`, not a public release.

**Shared writer repair:** The D-57 CLI previously replaced the archive
atomically without serializing its archive/key/tip transaction. The shared
entrypoint now uses a cooperative store lock for all commands. Its 45-test
suite passed, including 16 concurrent Algo/Pi appends, verification of all 17
records including bootstrap, and recall of every task. The raw codec API is
outside this CLI concurrency guarantee; Windows locking remains unqualified.
See the D-57 package's `docs/lessons-learned.md`.

**Follow-up qualification:** The focused Algo group passed 172 tests with
21 skips. The isolated installed-wheel probe passed native write/recall,
restart, `/lesson`, `/memories`, YOLO, harness refresh, and corrupt-tip refusal
without touching live memory or creating plaintext memory files. Source parity,
repository Ruff, scoped mypy (9 files), source-archive/wheel build, and Twine
checks passed. M8's first refresh exposed a production-native-release fixture
that improperly used the local CLI version; the fixture now uses a release
version and an explicit test retains local-build rejection. The packager was
not weakened. The final installed-wheel run, `ALGO_TEST_REQUIRE_RIPGREP=1
~/Code/Algo-cli-local-20260916-d057-yolo/.venv/bin/pytest
tests --junitxml=/tmp/algo-d057-final-suite.xml`, passed 6,119 tests with
41 skips, no failures, and current postwrite evidence checks (124.04 seconds).
The refreshed Nathan receipt passed 17/17 correctness probes. The final M8
receipt passed 9 local metrics with 5 external metrics blocked, none failed;
M9 accepted the refreshed bindings while retaining 13 blocked requirements.

**Local activation and live refresh:** The normal `~/.local/bin/algo-cli`
now points to the separately installed exact wheel at
`~/Code/Algo-cli-local-20260916-d057-yolo/.venv/bin/algo-cli`.
`algo-cli --version` reports `0.19.2+local.d057.yolo.20260916`.
Private config and old-launcher backups were created before enabling the four
D-57 settings. Echo remains disabled and optional; the saved workspace is
preserved. A read-only installed-runtime probe passed D-57 doctor and prompt
recall, refreshed the real harness, and found/read the new YOLO skill under
protected retrieval. It observed sequence 41 unchanged across the probe and
unchanged configuration, monitored credential files, and memory-store bytes;
no live memory write was performed. Sequence 39 above is the earlier doctor
observation, not a claim that no other actor has appended since then.
The eligible index has 789 records, with 220 embeddings ready and 569 pending.
YOLO remains user-activated and session-only; restart did not activate it.

**Delivery limits:** This is an activated local development build, not a
GitHub/PyPI release. The previous release environment remains intact, and
already-running CLI processes need restarting to load the new code. Legacy
memory was not automatically imported. External M8 browser requirements,
Windows D-57 locking, raw-API concurrency, and daemon recovery were not
qualified. Harness refresh indexes resources; it does not install runtime code
or prove a measured effectiveness gain.

## 2026-09-16 - YOLO Still Prompted and Completion Recovery Stopped Early

**Observed symptom and confirmed cause:** The activated YOLO build still
prompted for shell commands. Its implementation only issued preapproval for
actions already classified as session-preapproval; the tests explicitly
expected shell/file prompts instead of the user's observable no-prompt
workflow. Separately, a second premature model answer ended verification
recovery immediately despite the configured four-round recovery window.
New regression tests reproduced both defects. The exact sequence of the user's
failed research run was not recovered, so a rejected verifier is not asserted
as that run's confirmed cause.

**Repair:** Following explicit user authorization, issue independent one-use
YOLO grants for registered session/action-time actions within scope, and
generate exact runtime confirmation receipts from the live user activation.
Retain forced reviews, handoff/credential restrictions, existing path and
safe-mode denials, backend protections, child isolation, and verifier evidence.
Only direct user input changes protection settings. Continue premature-answer
recovery within both the four-round and configured work-iteration budgets;
exhaustion preserves changes and reports the actual verification limit rather
than claiming success.

**Verification observed:** The new actual-dispatch test writes a real file,
runs Python assertions through the real shell tool without requesting input,
and clears the completion gate only after the successful check. Tests cover
concurrent independent grants, forced review, copy/child/exit/workspace
revocation, retained safe mode, later successful recovery, and failed verification.
The isolated installed-package D-57 probe also passes real shell/write dispatch
with input configured to fail if any approval is requested. Repository Ruff,
scoped mypy (4 files), sdist/wheel-from-sdist, Twine, and installed-source parity
passed. Nathan passed 17/17 deterministic probes; M8 passed 9 local metrics with
5 external metrics blocked, none failed; M9 accepted current bindings.
The final exact-wheel suite passed 6,129 tests with 41 skips and no failures
in 129.11 seconds (`/tmp/algo-yolo-approval-fix-final-suite.xml`). Normal
`algo-cli --version` now reports `0.19.2+local.d057.yolo.20260916.1` from the
separate `Algo-cli-local-20260916-yolo-approval-fix/.venv` installation.
Activation passed current parity and M9 verification, preserved config bytes,
and verified live D-57 at sequence 41 without a memory write. The prior launcher
is retained at `~/.local/bin/algo-cli.pre-yolo-approval-fix-20260916`.
The first activation preflight rejected a missing M9 report-path argument before
any mutation; correcting the wrapper argument did not change a qualification
rule. Existing CLI processes must exit/relaunch to load the corrected code.
The final real-home refresh passed protected retrieval of the corrected YOLO
skill and verified D-57 prompt recall. Monitored config, credential, and memory
bytes remained unchanged; the index has 789 eligible records with embeddings
still partially pending.

**Prevention and limits:** Specify user-visible acceptance criteria first:
activate through the interactive dispatcher, execute an actual shell command,
and prove that no approval channel is used. A large passing suite can preserve
the wrong requirement. Test premature answers as well as tool-heavy recovery.
The new local build is `0.19.2+local.d057.yolo.20260916.1`. Workspace-bound
consent is not an OS sandbox: shell processes retain the user's system
permissions. Unknown/unavailable actions are not made supported, and unverified
work is not relabeled as verified. No live memory or research artifact was
changed by qualification, and no paid provider run or public release was used.

### Follow-up - Cross-Workspace Read-Only Actions Had No YOLO Grant

**Component, symptom, and confirmed cause:** Nathan's observation baseline was
cwd-scoped, while YOLO only granted session/action-time policies. Ordinary
read-only actions use `ConfirmationMode.NONE`, so sibling D-177 reads and
listings had no grant. Eight new cases reproduced the denial before repair.
The previous no-prompt tests did not cover cross-workspace observations.

**Repair:** Genuine owner-bound activation now issues independent one-use,
concrete-target grants for curated read-only workspace observations beyond
cwd. Ordinary modes retain cwd-scoped baselines. File mutations remain
workspace-scoped. Sensitive targets, backend safeguards, caller ceilings,
changed-target checks, consumed-grant denial, and child/copy/exit/workspace
revocation remain enforced. Clarify these boundaries in B51, the shipped
YOLO skill, and posture text rather than recommending shell workarounds.

**Verification observed:** Source and exact-wheel focused suites passed
124 tests each. Ruff, scoped mypy (2 files), sdist/wheel-from-sdist, Twine,
and installed parity passed. The exact wheel successfully dispatched real
D-177 report reading, listing, search, and read-only slash aliases from the
saved `codec-research-fork` workspace, with zero prompts. Monitored config,
credentials, D-57 store, report, and seal bytes remained unchanged. Doctor
reported healthy sequence 42 throughout that probe. The isolated installed
D-57 write/recall/restart and corrupt-tip refusal probe passed. Nathan passed
17/17; M8 passed 9 local metrics with 5 external blockers and no failures;
M9 accepted current bindings (29 verified, 13 blocked, none failed).

**Prevention and remaining limits:** Test sibling folders with absolute,
relative, and home-expanded paths through actual dispatch, not raw tools or
mode-only assertions. New grants are read authority, not external-write
permission or an OS sandbox. The final exact-wheel suite passed 6,143 tests,
41 skips, and no failures in 111.92 seconds
(`/tmp/algo-yolo-cross-workspace-final-suite.xml`). Normal PATH was activated
after fresh parity and M9 verification and now reports
`0.19.2+local.d057.yolo.20260916.2` from the separate
`Algo-cli-local-20260916-yolo-cross-workspace/.venv` wheel installation.
Config bytes and the saved workspace were preserved, D-57 remained healthy,
and the prior launcher is retained as
`~/.local/bin/algo-cli.pre-yolo-cross-workspace-20260916`. The post-activation
actual D-177 dispatch probe passed with zero prompts and unchanged monitored
state. Real-home refresh retrieved the corrected skill and D-57 prompt,
preserving monitored credentials/config/memory bytes (sequence 42). There are
789 index records; embeddings remain partly pending. Running CLI processes
must quit/relaunch and re-enter YOLO; refresh cannot replace loaded code.
No public release or paid provider benchmark was performed. External browser
qualification is unchanged, and no model-quality benefit is claimed.

### Follow-up - Action-Program Format Was Misreported as Missing Authority

**Component and observed symptom:** YOLO `action_program` stopped with
`program outputs must be a non-empty list` and `attempts to set runtime-owned
fields: cwd`. Both results misleadingly began `Blocked by runtime authority`
despite valid outer grant/confirmation, and the model claimed noninteractive
trusted approval was unavailable.

**Confirmed cause and evidence boundary:** Omitted/null outputs already
defaulted to the final step, but an explicit empty list did not. The compiler
forbade every nested cwd value, even one matching the active workspace.
Regression programs reproduced both failures before repair. The user's full
plans were truncated: empty outputs and redundant cwd are reproduced causes,
not proof of the hidden values. The reported compiler errors do not establish
the model's claimed approval failure.

**Repair:** Normalize empty outputs to the existing final-step default and
redundant active-workspace/null cwd for runtime-cwd-bound tools before freezing
the program. Preserve the caller's plan and equivalent frozen binding. Retain
conflicting-workspace, cfg/safe-mode, invalid type/reference, caller-ceiling,
effect-finality, and nested-authority checks. Label compiler errors separately
from missing outer authority, and teach the schema, A12b, skill, and prompt
to correct format within existing authority. Write and verifier remain separate
supported version-1 calls; no effect restriction was removed.

**Verification observed:** Source and exact-wheel focused suites each passed
245 tests. Ruff, scoped mypy (2 files), sdist/wheel-from-sdist, Twine, installed
parity, and Nathan 17/17 passed. Actual YOLO dispatch runs shell programs with
omitted/null/empty outputs and writes/verifies a temporary file with matching
nested cwd and empty outputs, using input that fails on any prompt. The
isolated D-57 write/recall/restart/corrupt-tip probe passed those programs too.
Actual D-177 sibling read/list/search dispatch still passed with monitored
config, credentials, memory, report, and seal unchanged (healthy sequence 42).
M8 passed 9 local metrics, with 5 external blockers and no failures; M9 accepted
current evidence bindings. The final exact-wheel suite passed 6,165 tests,
41 skips, and zero failures in 113.40 seconds
(`/tmp/algo-yolo-program-compat-final-suite.xml`). Fresh parity and M9 checks
passed before activation. Normal PATH now launches the separately installed
`Algo-cli-local-20260916-yolo-program-compat/.venv` wheel and reports
`0.19.2+local.d057.yolo.20260916.3`, superseding the prior `.2` local build.
The previous launcher is retained at
`~/.local/bin/algo-cli.pre-yolo-program-compat-20260916`. Activation preserved
config bytes and the saved codec workspace, with D-57 healthy at sequence 42.
Post-activation isolated program write/verification, actual D-177 read-only
dispatch, and real-home harness refresh/retrieval of the updated skill and
D-57 prompt passed. Monitored config, credentials, memory, report, and seal
bytes stayed unchanged in the relevant live probes. The index has 789 records
with embeddings partly pending.

**Prevention and limits:** Qualify model-shaped composite plans through real
outer and nested dispatch, not only direct actions. Distinguish optional-field
normalization, malformed arguments, inner authority, forced review, and missing
verification. Do not auto-retry uncertain effects to repair schema errors.
No S-10 script or its claimed research results were created by qualification,
and no public release or live provider effectiveness test was performed.
Existing CLI processes require a restart after installation; refresh indexes
resources but does not replace loaded code.

### Follow-up - Known write refusals, denied programs, and unbounded YOLO work

**Observed symptom:** In YOLO, `write_file` on an existing path was labeled
`unknown_outcome` and created a retry barrier. A later `action_program` that
reported `denied` still carried an "Unknown outcome" warning. After a failed
script run, the same command was skipped until an unresolved outcome was
reconciled. Independently, the default 24-round `/toolmax` (hard-capped at 128)
stopped long YOLO sessions before the work finished.

**Confirmed cause:** Invoked `UNKNOWN_POSSIBLE` mutations were flattened to
unknown even for controlled `Error:` file refusals and structured program
`failed`/`denied` JSON. Observation did not retire workspace-unknown ledger
entries. The interactive loop always used `min(128, max_tool_iterations)`.

**Repair:** Existing-file writes without overwrite are preflight denials.
Structured program statuses are preserved. File-tool `Error:` results stay
failed, not unknown. A fresh workspace read/list reconciles unknown workspace
effects so the same action may run again. Live YOLO now returns no tool/model
round cap (`work_iteration_limit` is `None`) and no verification-recovery
round cap; children and ordinary modes keep the saved `/toolmax` and four
recovery rounds. Shell mutations still require an explicit workspace verifier.
Saved `max_tool_iterations` is unchanged and applies after YOLO exit.

**Verification observed:** Focused source tests covering YOLO mode, dispatch,
Arthur outcomes, run contracts, progress recovery, and slash/overview helpers
passed, including a six-tool YOLO chat with `/toolmax` 2 and a YOLO run
contract at the unbounded work ceiling. Scoped Ruff and mypy of the touched
modules passed. This is not a full-suite, M8, or hosted qualification.

**Prevention and limits:** Do not treat every `Error:` prefix as a known
no-effect failure; browser adapter losses remain unknown. Unlimited YOLO work
is session-only and is not inherited. Ctrl+C still stops a run. No public
release.

### Follow-up - Release preflight found unsafe slash inspection and capture rules

**Observed symptom:** The release-preflight suite reported that `/memories`
output was not captured, while mutating `/google gmail-draft ...` output was
captured. Review then showed that arguments such as `/host status`, `/model
status`, `/system status`, and `/goal show` could be classified as inspection
even though those handlers treat nonempty arguments as mutations. Scoped mypy
also rejected assigning an optional native context value to `num_ctx`.

**Confirmed cause:** A shared output-capture allowlist had grown to include
whole command families whose read and write forms use the same command name.
The policy engine also reused generic inspection words across handlers with
different argument contracts. Type narrowing occurred through a helper that
mypy could not prove at the assignment site.

**Repair:** Restore `/memories` capture and classify output per command and
argument. Empty `/host`, `/keepalive`, `/model`, `/system`, and `/theme` calls
are read-only; `/goal status` is read-only; mutating or ambiguous arguments are
not captured and still require the normal policy path. Keep the existing
command-specific `/config`, `/google`, `/kernel`, and `/plugins` rules. Assert
the native context is present before assigning the already-validated value.

**Verification:** Adversarial tests cover the misleading `status`, `show`,
`clear`, `resume`, and free-text forms, plus output capture for both read-only
and mutating commands. The first candidate-wide run passed 6,230 tests with 41
skips and failed only the intentionally strict stale-M8 check after the release
version and workflow changed. Alice was regenerated with 10 successful
publish/kill/restart recoveries; Nathan passed 17/17 probes and 31/31 workloads
with zero policy escapes, duplicate mutations, or unverified completions; M8
passed 9 local metrics with 5 external metrics still blocked and none failed or
unverified; M9 accepted the current bindings with 29 verified, 13 blocked, and
none failed. The exact installed `0.20.0` source parity check found 286 Python
files with no divergence. Ruff, compileall, public-source scan, the locked
dependency audit, the legacy compatibility dependency audit, and mypy over 77
source files passed. The final suite passed 6,231 tests with 41 skips and no
failures in 104.87 seconds. Hosted qualification and public release remain
pending and must not be inferred from these local checks.

**Prevention and limits:** Read-only status is a handler-specific contract, not
a property of an argument word. Any command family added to output capture must
include negative tests for its mutating forms. Generated qualification JSON
must be written with the runner's explicit `--output` option; stdout from a
passing run does not update the checked-in receipt. Provider-shaped fake tokens
are also public-source and public-history findings. Use non-provider-shaped
placeholders before committing fixtures. The first local feature commit retained
such a fake in its blob history, so the release candidate was rebuilt as one
reviewed squash on `release/v0.20.0`; a single-branch clone passed the history
scan. The unpushed recovery branch remains local and must not be pushed.

## 2026-09-16 - Saved 131k Stamp Capped DeepSeek V4.1 Flash; /reload Dropped YOLO

**Component and symptom:** After the catalog listed DeepSeek V4.1 Flash as a
1M native window, the live footer still showed `cap 131.1k`. `/reload` then
left the session in `execute` even when the user had typed `/mode yolo`.

**Confirmed cause:** Saved `num_ctx: 131072` (a leftover V3.1/remote stamp)
was treated as an explicit `/ctx` override and beat the native 1,048,576
window. `/reload` copied disk `session_mode: execute` onto the live config.
Separately, `reload_runtime()` reloads `algo_cli.session_mode`, replacing
`_YoloActivation`; an `isinstance` check against the new class dropped a
still-valid this-process marker.

**Repair:** Remote catalog stamps smaller than the live native window no longer
cap cloud/xAI/ChatGPT models; custom `/ctx` values that are not those stamps
are kept, and local GGUF allocations stay conservative. Live YOLO is skipped
when copying disk `session_mode`, re-bound after the module reload, and
recognized by duck-typed activation fields so class identity is not required.
YOLO remains session-only and is not persisted or inherited.

**Verification observed:** Focused source tests covering model profile, model
info, context accounting, YOLO activation, and `/reload` passed. Scoped Ruff
of the touched modules passed. This is not a full-suite, M8, or hosted
qualification. Existing CLI processes require a restart after installation.

**Prevention and limits:** Footer and compaction must use
`effective_context_limits`, not raw `cfg.num_ctx`. Do not treat `/reload` as a
session-mode reset. No public release.

## 2026-09-16 - Alice Crash Qualifier Assumed the Old SwiftPM Bundle

**Component and symptom:** Native Alice process-kill qualification failed with
`alice_crash_process_identity` in both M8's focused suite and the broad suite.
The initial broad run had 6,090 passing tests, 41 skips, one failure, and two
postwrite evidence checks deferred. No failed metric was counted as passing.

**Confirmed cause:** This Mac's toolchain defaults to `swiftbuild`, launching
`swiftpm-testing-helper` with the declared `AustinCoreTests.xctest` bundle.
The ownership checker only recognized the older native SwiftPM aggregate
`AustinNativeControlPackageTests.xctest`. A live owned-publisher diagnostic
showed both normal and wide `ps` output; truncation was not the cause.

**Repair:** Recognize the two known test bundles only when a resolved command
argument points into this checkout's `.build` tree. Preserve the publisher
ancestry check before SIGKILL, reject foreign/symlinked-outside bundles and
unknown/malformed commands, and exclude bundle-like ancestors outside `.build`.
Bind `Package.swift` into the crash receipt's source digest.

**Verification:** The focused crash-test group passed, including the actual
process-kill/restart test. Repository-wide Ruff and scoped mypy passed.
`scripts/henry_austin_alice_crash_qualification.py --trials 10` regenerated
the DEBUG receipt with 10 publishes, 10 process kills, and 10 orphan recoveries.
`scripts/henry_m8_qualification.py` then passed all 9 local metrics, with
5 external metrics blocked and none failed. The fresh artifacts are bound in
the evidence ledger; `scripts/arthur_m9_completion_audit.py --write-report
--expect-blocked --quiet` succeeded without lifting the external blockers.
The final full suite passed 6,097 tests with 41 skips and no failures; the
current crash receipt and postwrite evidence checks were included.

**Prevention and limits:** Test-runner identity depends on the build engine.
Validate known products and owned paths plus ancestry instead of accepting any
XCTest-looking process, or weakening the ownership check. This is DEBUG test
process evidence; it does not qualify a signed production service, TCC,
Keychain, power-loss durability, or secure erasure.
## 2026-09-20: Sticky Footer Was Silently Disabled and Broke the Hosted Suite

**Issue:** PR #64's generation footer passed its four focused tests but did not
activate on a real terminal. The Ubuntu suite later stopped inside pytest's own
progress reporter, source-bound qualification was stale, and the dependency
audit rejected `anyio 4.13.0`. Post-push review also found that redirected JSON
runs could emit terminal controls, narrow terminals repainted continuously, the
plain footer omitted the runtime-cap warning, and abrupt POSIX exit or suspend
could strand a restricted scroll region in the caller's shell.

**Confirmed causes:** The implementation read `os.terminal_size.rows`, although
the real API exposes `lines`; `start()` swallowed the resulting `AttributeError`
and disabled the footer. The tests supplied a fake `rows` attribute and patched
the process-wide `shutil.get_terminal_size`, which leaked into pytest reporting.
Resize repainting also did not clear the old footer row. Terminal dimensions
were queried through the process default rather than the selected output
stream, and refresh compared untruncated input with stored truncated output.
The wrapper did not distinguish a JSON sink, and the signal path initially used
buffered stderr recursively; an immediate SIGTERM could interrupt that stream
write and prevent cleanup. Separately, CI reported CVE-2026-63374 and
CVE-2026-64847 in `anyio 4.13.0`, fixed in `4.14.2`. The local Swift toolchain
used the owned `AustinCoreTests.xctest` bundle while the crash qualifier
recognized only the older aggregate bundle name.

**Repair:** Use the real `terminal_size.lines` contract and the selected stream's
file descriptor, keep generation output inside the reserved scroll region,
clear the prior row on resize, compare equally truncated output, and patch only
the module-local size helper in tests. Suppress the footer for JSON sinks, mirror
the runtime-cap chip, require VT support, and restore terminal margins before
SIGTSTP, SIGTERM, and SIGHUP. The emergency reset uses unbuffered descriptor I/O
plus a bounded drain/settle step so an interrupted buffered write cannot swallow
it. Bind the new runtime module and tests into Nathan and M8 source manifests.
Refresh the lock to `anyio 4.14.2` on supported Python versions. Recognize both
known Swift test bundles only when a resolved argument remains inside Austin's
`.build` tree and publisher ancestry matches.

**Verification:** The non-editable installed/source parity check passed with 285
Python files and no divergence. The exact dependency audit reported no known
vulnerabilities. The ten-trial Alice process-kill/restart receipt passed. Nathan
passed 17/17 probes and 31/31 workloads with no policy escapes, duplicate
mutations, or unverified completions. M8 passed all 9 local metrics while
retaining 5 external blockers and no failures. The current final suite passed
6,132 tests with 41 platform skips and no failures/errors in 96.032 seconds;
repository Ruff, mypy over 288 source files, and compileall passed. Ten
consecutive immediate-SIGTERM pseudo-terminal trials observed both footer paint
and terminal-margin reset before process exit. M9 accepted the current Nathan,
M8, and ledger bindings while preserving 13 known external blockers. Hosted
checks for the next pushed revision remain the authority for Linux, Windows,
and GitHub policy state.

**Prevention and limits:** Exercise real standard-library return types, avoid
monkeypatching shared stdlib modules in tests, bind every new runtime path into
qualification manifests, and treat dependency advisories as independent gate
failures. Use a real pseudo-terminal for terminal lifecycle checks; a fake TTY
does not cover signal-time buffered-I/O races, every terminal emulator, resize
race, multiplexor, or remote shell. The repository still carries an optional
Echo Veil dependency for legacy qualification even though Echo is retired as a
memory authority. This repair made no Echo memory call or write; removing that
legacy CI/runtime integration remains separate continuity-migration work.

## 2026-09-20 - Upgrade Qualification Used a Stale Predecessor and Bypassed `uv-pip`

**Component and symptom:** The `v0.20.0` delivery preflight initially passed
upgrade tests from published `0.18.0`, even though PyPI's current predecessor is
`0.19.2`. After correcting that pin, the pipless `uv-pip` case failed because
the smoke test expected the installed updater to identify the environment as
`pip`, then replaced the package through a test-owned `uv pip install` command.

**Confirmed cause:** The release fixture's version, wheel URL, digest, and size
were never advanced after the `0.18.0` release. Its special `uv-pip` branch
preserved a one-time bootstrap workaround for behavior that public `0.19.2`
already fixed, so that branch did not exercise the published updater at all.

**Repair:** Pin the exact public `0.19.2` wheel by version, URL, SHA-256, and
size. Require its installed updater to identify every manager accurately. Keep
the pipless-environment probe, but make `uv-pip` run the same real
`algo-cli update` entrypoint as the other POSIX managers. Remove the manual
upgrade bypass and report that no bootstrap is required. Add a regression test
that rejects a return to the bypass.

**Verification:** The focused upgrade-test module passed 40 tests and scoped
Ruff passed. Real isolated macOS upgrades from the pinned `0.19.2` wheel to the
locally built `0.20.0` wheel passed for `pip`, `pipx` with both `pip` and `uv`
backends, `uv tool`, and pipless `uv-pip`. Every run verified 329 predecessor
files and 333 candidate files against wheel bytes, preserved 11 seeded state
files plus SQLite integrity, and passed a repeat update. Final rebuilt artifact
digests, the full suite, hosted operating-system jobs, and publication remain
pending.

**Prevention and limits:** Every release must advance the predecessor fixture
to the live PyPI latest version and pin its exact immutable bytes. A passing
upgrade from an older package is not predecessor qualification, and a
test-owned package-manager command is not evidence that `algo-cli update`
works. Local macOS manager coverage does not substitute for hosted Windows and
Linux qualification or public post-publication install and upgrade checks.

## 2026-09-21 - Whole-Codebase Jev-Assisted Review (Completed; Repairs Pending)

**Component and scope:** Review the current `release/v0.20.0` working tree with
separate hardening, bug-hunt, quality-of-life, and quality-of-service passes.
The tree starts at `aed8e31b0d3be7358a25785a01f2fc7637261adf`, four commits
ahead of `origin/main`, with uncommitted Continuum integration changes. This is
a review checkpoint, not a repaired or release-qualified state.

**Observed evidence:** Shared and private Continuum verification, status,
and bounded context validation passed with no critical blockers or repair queue.
Jev's first hotspot-ranking request was rejected because repository paths were
invalid candidate IDs; a single corrected request used neutral IDs and ranked
release/workflow authority, installation, packaging, and the large runtime/tool
entry points highest for inspection. The focused Continuum tests passed 39
tests and repository Ruff passed. The first full run passed 6,224 tests with 41
skips and 26 failures: 24 exercised the still-required legacy Echo dependency in
an environment where it was absent, and two correctly rejected qualification
artifacts made stale by the dirty source tree. Mypy found a generated action-spec
risk-type mismatch and an existing Python 3.10 `tomli` import-ignore problem.

**Confirmed unresolved findings:** The maintainer confirmed that Echo Veil is retired and
must no longer be a selectable Algo memory backend. The tree still contains Echo
selection fields, runtime branches and tools in 23 production files, plus a
required dependency group, 36 test files, qualification scripts/workflows and
current documentation. Historical lessons may retain dated evidence, but active
configuration, runtime, dependency and qualification surfaces require migration
to Continuum or removal. This is not only dead-code cleanup: a temporary malformed
`config.json` reproduction made `Config.load()` set `echo_veil_enabled: true` and
`echo_veil_protection: required` while leaving Continuum disabled. Normal startup
then enters the Echo auxiliary preflight, so corrupt or malformed configuration
can still reproduce an Echo-branded startup stop after Echo retirement. The
fail-closed branch must preserve continuity safety without selecting a retired
backend. Jev supported this conclusion only after receiving the source trace and
executed reproduction. Separately, `_reconciliation_counts()` reads only the
first 128 lines of each accepted receipt file and does not mark that truncation
as incomplete. A 129-line local reproduction placed an unresolved memory
mutation on the final line; the function returned zero unresolved operations and
`receipt_scan_incomplete: false`. The new Continuum adapter also rewrites falsey
non-object `sources` and `depends_on` inputs with `value or {}`. An executed
direct-call probe supplied empty lists and observed empty objects at the backend
boundary, bypassing Continuum's canonical object-type rejection and weakening
provenance validation. The action-program compiler rejects that type mismatch,
but ordinary direct model tool dispatch does not enforce annotations. No repair
has been applied yet.

The Continuum cutover also does not inherit Irene's protected-root boundary.
`protected_tool_policy_error()` returns immediately unless Echo is selected;
the Continuum-specific preflight rejects several legacy memory actions but not
protected filesystem access, `run_shell`, or the unqualified Cobalt browser.
A synthetic owner-private `CONFIG_DIR` probe returned its canary through
`read_file` with Continuum selected, while the same probe was refused with Echo
selected. YOLO grants ordinary observations outside `cwd`, and the generic
sensitive-path list does not classify `.algo_cli`, so this contradicts the
documented claim that YOLO retains memory protections. Treat this as a
release-blocking hardening regression until the backend-independent protection
is restored and tested. Jev supported the finding after receiving the source
trace and executed probe; it did not independently discover it.

An end-to-end YOLO probe confirmed the same boundary loss through the ordinary
shell path: after a user-initiated `yolo` mode selection, preflight allowed
`run_shell`, the action was admitted without a prompt, and `cat` returned a
canary from a synthetic `.algo_cli/private-memory.txt` outside the workspace.
This is stronger evidence than the direct policy-function probe because it
exercised mode selection, grant preparation, preflight, approval, and command
execution together. The repair must therefore cover shell access as well as
file-tool path checks.

**Working lesson and remaining limits:** Jev ranking is an investigation order,
not a defect, severity, or cleanliness verdict. Keep exact paths in candidate
text and use bridge-safe neutral IDs. Every candidate finding still needs a
source trace, caller/test inspection, and a deterministic reproduction or
contract proof. Passing focused tests do not qualify the dirty tree, installed
runtime, hosted operating systems, or release. A retired dependency must not be
reinstalled merely to turn its obsolete contract green; first remove or replace
the active contract and keep only explicitly justified compatibility handling.
Bounded receipt scans must expose every omitted region as incomplete and must not
report a clean reconciliation count after silent truncation. Update this entry
with confirmed causes, verification, and any actual repairs instead of creating
duplicate entries for the same review.

For asynchronous and stateful behavior, build review packets around the complete
transition: initiating action, pending operation, shared state, completion or
failure handler, and displayed result. Run invariant-based adverse-order probes
even when Jev rejects a candidate. Record whether Jev found the candidate before
execution or only supported it after seeing the reproduction; the latter is
evidence interpretation, not independent discovery. Retain a sanitized packet
recipe with source hashes, exact ranges, question version, assumptions and probe
IDs so the judgment can be reproduced without credentials or private payloads.
The first post-reproduction Jev check supported the Continuum input finding; it
did not discover it independently. A separate malformed-provider-call probe
kept original, serialized, normalized and expected-result counts equal at four,
including duplicate-ID quarantine. Therefore the nearby `zip()` calls are not a
reported defect on current evidence; revisit only if a producer can mutate the
retained call list between those operations.

The core file tools exposed two separate bounded-work defects. `read_file()`
uses `Path.read_text()` before applying `max_chars`; a 32 MiB temporary-file
probe requested one returned character but reached about 67 MiB of traced peak
allocation. Its output is bounded, but its I/O and memory use are not, and a
non-default `start_line` adds another full-text split. `list_directory()` sorts
the complete iterator before slicing: a `limit=1` probe consumed all 25 test
entries. It also labels an exactly-full result as truncated and reports a
nonempty directory as empty for `limit=0`. Stream or incrementally scan bounded
file content, validate directory limits, inspect at most `limit + 1` entries,
and test both resource consumption and honest truncation state. Jev supported
the `read_file` conclusion after receiving the source and executed memory probe;
it did not discover the defect independently.

A Standard Codex Security scan was sealed as
`394a543a-78c9-4b5e-b95b-7da92c6361ed` against snapshot
`codex-security-snapshot/v1:sha256:53bebf5a84a6022484190379f5478b711ffe78bdbd24acb26f3a60c4d8d8b69e`.
It reported the Continuum/YOLO protected-memory regression at medium severity
and the file-inspection resource-exhaustion defect at low severity. Coverage was
explicitly partial: seven security surfaces were reviewed across a 791-file
inventory, but two independent security workers became nonresponsive and
returned no usable results. The parent review validated both findings with
source traces and bounded reproductions. Cobalt URL and tab-identifier handling
remains deferred because the receiving browser service is outside this
repository, so the client-side forwarding behavior alone does not establish a
security impact. The scan's working-tree-change warning was emitted while this
lessons entry was being updated; no product repair was applied during the
review.

Cross-language and delivery checks completed during this checkpoint: the
focused Python release, upgrade, packaging, authority, and daemon suites passed;
Go tests, race detection, 68.2% statement coverage, vet, and govulncheck passed;
Rust formatting, Clippy, seven tests, and RustSec audit passed; Austin passed 89
Swift tests; and the website passed its production build, eight Node tests,
ESLint, and a zero-vulnerability npm audit. An exact `0.20.0` sdist and wheel
built, and the isolated wheel smoke passed with 804 installed corpus records.
All five workflow YAML files parsed and all 130 external action references were
full-SHA pinned. These checks establish reviewed surfaces, not release
qualification for the dirty tree.

The installed `0.20.0` daemon is currently stopped. Its retained log records a
second clean SIGTERM shutdown on 2026-09-11 after the 2026-09-10 restart, with
bounded drain and no crash signature. Phase 1 intentionally has no launchd
registration or automatic restart, so this is a persistence/operations gap,
not a newly demonstrated daemon implementation failure. The signal sender is
still unknown; no daemon restart was performed during this review.

The Astra model-discovery repair is present in the current commit: the alias,
subscription-model set, response-transport capability handling, picker label,
and selection test all include `gpt-6-astra`. A live authenticated catalog call
during this review returned Astra plus Sol, Terra, Luna, and `gpt-5.5`. The
earlier missing-Astra symptom is therefore not reproduced in this checkout and
should not be carried as an open defect. The static fallback-list comment is
misleading because discovery failure intentionally returns no advertised
models, as an existing test requires; this is documentation debt unless product
policy changes to allow verified fallback selection.

### 2026-09-21: Native Continuum Local Repair

**Operational correction:** The working `.venv` was incorrectly assumed to be
test-only. A late launcher check proved `~/.local/bin/algo-cli` points into
`Algo-cli-yolo-mode/.venv/bin/algo-cli`, so the non-editable reinstall changed
normal launches too. The earlier test-only/no-live-change statements were wrong.
Resolve the normal launcher and interpreter before any environment sync.
The saved config initially selected the retired adapter and was explicitly
converted to native Continuum. At 15:59 CDT a later writer restored the retired
Echo/D-57 fields and removed `continuum_enabled`; the writer is not identified,
and no Algo process remained when the rewrite was diagnosed. Startup correctly
returned `memory_config_requires_repair` instead of interpreting those fields as
Continuum. The new explicit `algo-cli config memory repair` command validates a
closed JSON object, retains an exact mode-0600 digest-named backup, removes only
retired memory selectors/repair marker, and sets `continuum_enabled=true`. The
live repair retained
`~/.algo_cli/config.json.before-continuum-21b9946aa5285ed3.bak`; every unrelated
value matched before and after, no retired selector remains, and the repaired
config is mode 0600. A stale retired binary can still rewrite its old schema;
close old Algo sessions before repair and treat a repeat as a distinct writer
investigation rather than silently looping the migration.

The actual normal launcher then exited 1 during protected auxiliary preparation:
the goal ledger had schema 1 while schema 3 was required, and an existing trusted
goal-store anchor was at sequence 1. The runtime correctly refused the conflict.
No staged transaction existed and neither earlier recovery copy verified against
that anchor. The new explicit `algo-cli config memory repair-goal` path archives
the exact legacy bytes, preserves only the user-authored goal and cwd as blocked,
non-resumable state, strips untrusted progress/reason text, and publishes the
successor at anchor sequence 2. It never resets the anchor or silently resumes
work. The live archive is under
`~/.algo_cli/recovery-backups/goal-ledger-conflict-930dde63a7459101/`.
After both repairs, the actual PATH `algo-cli doctor` completed with exit 0.
Its `DEGRADED` result is limited to safe mode being off and auto-approval being
on; all memory preparation reached normal startup. No model request was made.

The first repair attempt incorrectly treated a retired adapter name as a
Continuum compatibility contract. The maintainer explicitly corrected that assumption:
Continuum is independent of D-57, and neither D-57 nor Echo Veil may be selected
or used as a fallback. Current source now calls the native `continuum-memory`
CLI directly with fixed project/harness identity and explicit scopes. Retired
keys are input-detection only: ambiguous or malformed configuration stops before
model execution and preserves the original file for repair. Historical stores
and historical reports are unchanged. This remains unpublished source work;
the normal-runtime activation problem is recorded above.

The initial four native-memory/path/preflight suites passed 91 tests. A later
full run found obsolete backend expectations and stale source-bound artifacts.
Protected search also refused every ordinary request because `python -I` loaded
an older non-editable package while the parent loaded the checkout. Installing
this checkout into its test-only `.venv` restored the existing search suite;
the root-identity check was not removed. Verify both normal and isolated Python
imports before diagnosing such failures as product defects.

The boundary investigation also exposed aggregate and nested routes: slash
commands with file/browser side effects, Git diffs over protected descendants,
parent-directory metadata, and same-inode filesystem aliases. New regressions
exercise those routes with synthetic canaries and ordinary-workspace controls.
Native receipt scanning now examines all rows in a bounded file, reporting
incomplete scans rather than silently ignoring unknown outcomes outside a tail.
The independent candidate review identified four surviving issues and new
tests reproduced them: `symlink/..` validation/execution disagreement, Git
hardlink aliases, replacement between text-read validation and open, and an
unrecognized retired-protection string falling through to plaintext. The repair
now inspects path components before normalization, validates Git metadata and
NUL-delimited file inventory (including whitespace names), pins read descriptors
and ancestry, and rejects ambiguous retired config without activating a backend.
The regression fixtures use synthetic canaries; native Git exercises the alias
case, and ordinary file/Git controls remain available. The scoped suites pass.

The next full run reached 6,195 passes and 40 skips with only two stale-report
failures. CI's complete mypy command passed 77 files; the three path/Git modules
also passed an explicit check. Exact test-package/source parity passed for 285
Python files with no missing or unexpected modules. A fresh isolated installed
process exposes all 15 native tools, no retired backend modules/config fields,
and successfully verifies/reads shared and Algo-private Continuum. Qualification
reports are being regenerated through real runners; exact-commit hosted tests
and public delivery remain separate gates. The release skill's outdated Echo
audit instruction was corrected as part of the prevention work.

The clean wheel installed successfully with 795 corpus records. The actual
published `0.19.2` updater then upgraded to that local candidate through uv-pip
without a pip module, preserved all 11 synthetic state files, and passed repeat
update/payload checks. This is a macOS local-wheel test, not a public candidate
release, production Keychain check or other-platform proof. The initial final
installed suite had 6,197 passes and one expected successor-binding failure:
M9 still referenced the old M8 bytes. Append actual new M8/Nathan ledger evidence,
then regenerate and verify M9 before the last full suite. Keep the existing
milestone statuses blocked; source-bound local evidence is not external-browser
qualification. The first coverage run reached 67.87%, above the 57% floor,
but its stale-M9 failure was not counted as a passing suite.

Final verification after rebinding passed: the complete installed Python suite
exited 0 with 67.87% combined line/branch coverage against the unchanged 57%
floor; all 152 focused qualification checks passed; fresh Go race tests, seven
Rust tests, 89 Swift tests, and the website build/eight tests passed. M8 retains
nine passing local metrics and five blocked external metrics; M9 verifies that
blocked state. No commit, push or tag was made. The late normal-launcher finding
and the two explicit, evidence-preserving repairs above supersede the test-only
assumption and the earlier statement that normal startup remained blocked.
The read-only service smoke is not a full live agent mutation workflow, and
clean-commit hosted macOS/Windows/Linux delivery, external Cobalt qualification
and the daemon persistence decision remain open.

Verification commands: `PYTHONDONTWRITEBYTECODE=1 ALGO_TEST_REQUIRE_RIPGREP=1
.venv/bin/pytest tests --cov --cov-branch --cov-fail-under=57`, the configured
CI mypy command, `ruff check algo_cli tests scripts`, `go test -race -count=1
./...`, `cargo test --manifest-path harness-indexer/Cargo.toml --locked`,
`swift test --package-path native/austin`, website `npm test`, and the isolated
wheel/uv-pip upgrade runners. Final coverage XML is retained at
`/tmp/algo-native-coverage-final.xml`; the upgrade receipt is
`/tmp/algo-native-upgrade-uv-pip.json`. Keep log filenames outside
`COVERAGE_FILE.*`: coverage's parallel-data cleanup removed the final run's
redirected `.log` under that prefix. Its exit status and final XML were observed;
the prior failed run's surviving console log was not relabeled as passing.

Jev checked three bounded native-transport claims against source: it supported
direct native dispatch, non-overridable scope, and revision/readback binding.
It correctly left the all-callers recovery claim unresolved because the supplied
packet did not contain every caller. The 2,932-input-token advisory call took
about 356 ms with estimated provider cost $0.000123144. These judgments are not
execution evidence. The prevention lesson is to verify the current backend's
native contract and operation-expansion boundaries, not infer architecture from
old labels or restore obsolete dependencies to satisfy obsolete tests.

## 2026-09-21: Required Continuum Context Outgrew The Startup Budget

**Issue and cause:** The installed launcher crashed while computing the startup
footer. A live native request returned `REFUSE_BUDGET`: required shared records
and receipt metadata needed 12,477 bytes, exceeding Algo's fixed 12,000-byte
request. Private context at 6,000 bytes passed. Verification/status alone did
not exercise packet construction, so the earlier doctor smoke missed this path.

**Repair:** Retry only a validated size refusal, once per scope, preserving the
query and all required records, with a 32,768-byte ceiling. Verify every accepted
packet natively. Footer accounting now reports unavailable context without
crashing the REPL; actual system-prompt assembly still fails closed. No store,
trusted head, scope, record requirement, or fallback policy was changed.

**Verification:** Live source `prompt_context(Config.load(), ...)` retrieved and
validated shared context at 14,336 bytes and private context at 6,000 bytes.
`tests/test_continuum_context_budget.py` covers exact retry size, malformed and
oversized reports, bounded retry, verification refusal, UI recovery, and prompt
blocking. The surrounding Continuum, context, footer, command-discovery, Jev,
configuration, main-helper, tools and action-registry tests passed locally.
Installed-launcher qualification is recorded below when completed; these results
alone are not a public release or hosted-platform qualification.

**Prevention:** Test the actual context operation, not only backend health. Keep
required-state growth explicit and bounded; a display failure must not authorize
a model call without required memory. Jev's bounded-retry/preservation review was
advisory (736 input tokens, 350 ms); executable refusal tests are the evidence.

## 2026-09-21: Compact Command Discovery And Stable Footer Styles

**Issue and cause:** Completion and help rendered the entire slash registry,
including child commands and aliases. During generation a separate plain-text
footer renderer discarded the prompt's colors/styles. Rich's full-height live
answer renderer also did not account for the reserved footer row.

**Repair:** Keep runtime command compatibility, but show 12 common commands at
`/`, canonical roots while typing, and children only after the parent plus a
space. Default help shows common commands and eight categories; category/exact
command help and `/help all` retain the full reference. Render generation footer
content with the same prompt-toolkit theme/default styles and color-depth policy;
size Rich live output to the available rows. Preserve non-TTY behavior.

**Verification and limits:** The 79 command-discovery/footer/dispatch/display
tests passed. Additional tools/action-registry tests passed in the broader run.
Tests cover replacement offsets, aliases, every root's category/discoverability,
background/bold/foreground styles, wide-character clipping, and long live answer
height/completion. The reported repeated answer lines have a plausible viewport
cause, but the original provider stream was unavailable; do not claim that trace
proved a provider or rendering root cause. Jev reviewed discovery compatibility
advisorially (631 input tokens, 458 ms); it did not replace execution tests.

## 2026-09-21: Personal Catalog And Kernels Shipped In Public Packages

**Symptom and cause:** The maintainer's populated `docs/ALGO.md` catalog was
force-included in the wheel and sdist, and business-specific finance,
construction, and Acrobat modules were part of the `algo_cli` package and
kernel manifest. Nothing distinguished framework code from one user's library.

**Repair:** `docs/ALGO.md` is now an empty template. The harness indexes
`<config>/ALGO.md` when present; `/intelligence init` creates it from the
template. Personal kernels load from `<config>/kernels/kernels.json`, appended
to `sys.path` and unable to replace built-in names. The removed modules were
preserved locally with checksums before deletion. `check_public_release.py`
rejects any populated `ALGO.md` and personal-library paths in the tree and in
built artifacts; `check_public_history.py` exempts only already-published
history, per the owner's decision not to rewrite it.

**Verification and limits:** 6281 installed-suite tests passed with 40 skipped;
catalog-content tests read the developer's own catalog and skip in CI. Built
wheel and sdist contain only the 1.7 KB template. Earlier tags, public Git
history, and the published 0.19.2 files still contain the old catalog and
modules; this repair does not retract them.

## 2026-09-22: Chrome Pin Went Stale Between Local Qualification And Merge

**Symptom and cause:** The `main` CI run for the v0.20.0 merge failed the
Boron public-browser job with `hosted_browser_security_update_stale`. The pin
was `153.0.8010.36` (served 2026-09-08); Chrome had shipped `.47` and `.52`
since, and the 72-hour lag gate is measured against the newest stable release.
Nothing in the candidate touched the browser.

**Repair:** Pinned `153.0.8010.52` (VersionHistory serving start
`2026-09-18T00:49:42.244859Z`, release-at-ms `1789692582244`, deb sha256
`29e0e4b5af01213915ffdb7f4e49a11956dc5fc591165c85af8688dcdff907ac`).
Regenerated the dpkg lock by building the pinned stage through the
`dpkg-query` step on linux/amd64: 228 entries, sha256
`8b33f574a394cc249f5546a8f3c089aea2ab0d1c372d190acc74c7443381f52d`.
Substituting the old Chrome version into the new lock reproduces the old
digest exactly, so Chrome is the only changed package. The newer-but-stale
fixture moved to `.53` and the hosted observed-at fixture past the new release.

**Verification and limits:** 551 Boron tests passed locally. This refreshes
only the version pin; the hosted job still has to observe the live feed and
build the image. Because releases arrive roughly weekly, tag, dispatch, and
publication should follow a pin refresh within about three days.

## 2026-09-22: Public Website Described A Three-Release-Old Version

**Symptom and cause:** After v0.20.0 was published and verified, algo-cli.com
still advertised v0.17.0 on the install page, home badge, footer, docs index,
and the machine-readable release manifest. The site is deployed manually from
`website/` and had not been part of the last three release checklists.

**Repair:** Pointed every version surface at v0.20.0 with the immutable tag,
source revision `55a7ec5`, and the public wheel/sdist digests; added install
cards for in-place upgrade, personal catalog/kernel setup, Continuum
selection and `/memory doctor`, and optional Jev setup. Review corrected two
overclaims before merge: `config memory status` reports keyring anchors, not
Continuum selection, and a 0.19.1 install in a pip-free `uv pip` environment
cannot self-update. Benchmark data stays labeled with the v0.17.0 revision it
was measured on.

**Verification and limits:** `npm test` passed 8/8 after a fresh build and the
rendered `/install` contains no 0.17.0 reference. That is local build state
only; the public site changes when `npm run deploy:cloudflare` is run and its
result is observed. Prevention: the release checklist should include the
website manifest and a rendered-page check before publication is called
complete.

## 2026-09-23: Schemeless Ollama Host Failed Readiness

**Symptom and cause:** theodore_runtime_services.py:191 - ollama_server_ready fails for a host without a scheme (OLLAMA_HOST=127.0.0.1:11434), so the REPL runs a second `ollama serve` and skips every prompt

**Repair:** Added normalize_ollama_host(), which adds http:// when the scheme is missing. It is used in the ollama_server_ready /api/version probe and in start_supplemental_gateway's local_service_address check. Hosts that already have a scheme behave as before.

**Verification and limits:** tests/test_providers_fixes.py::test_ollama_server_ready_accepts_host_without_scheme (127.0.0.1:PORT, localhost:PORT and http:// probed against a real local HTTPServer) and ::test_start_local_ollama_host_does_not_spawn_for_schemeless_running_host. Both fail before the fix and pass after it.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Normalize user-supplied hosts at every probe and launch boundary, and test the documented schemeless form.

## 2026-09-23: Gateway Received A Schemeless Ollama Host

**Symptom and cause:** algo_cli/theodore_runtime_services.py:328 - the gateway was launched with the raw cfg.host, which has no http:// scheme, so it exited; Python then waited 20 to 45 s before reporting 'did not become ready'

**Repair:** start_supplemental_gateway now normalizes the host once (ollama_host = normalize_ollama_host(cfg.host)). It uses that value for both the loopback check and the gateway's `-ollama` argument, so the Go validateOllamaHost check gets a full http:// URL. The wait loop now checks GATEWAY_PROCESS.poll() on each pass. If the process has exited, it clears GATEWAY_PROCESS, reports 'Supplemental gateway exited with code N before becoming ready at URL' and returns False immediately.

**Verification and limits:** New test_supplemental_gateway_gets_normalized_host_and_fails_fast_on_exit: with host '127.0.0.1:11434' and a fake Popen whose process has already exited, the -ollama argument is 'http://127.0.0.1:11434'. The function returns False without sleeping (sleep is patched to fail the test), GATEWAY_PROCESS is None, and the error names the exit code.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Pass one normalized host to every child process, and check child exit while waiting for readiness.

## 2026-09-23: Agent Blocks Routed By The Active Model

**Symptom and cause:** theodore_runtime_services.py:88 - client_for_model picks Ollama Cloud or local from the active model's route instead of the agent block's model

**Repair:** model_routing.uses_ollama_cloud(cfg, model=None) now takes an optional model. For a block model that is not the active model, it returns False for xAI and ChatGPT models. Otherwise it returns cfg.cloud and is_cloud_model_name(model) and OLLAMA_API_KEY. Active-model behaviour is unchanged. client_for_model uses uses_ollama_cloud(cfg, model). The redundant require_cloud_api_key call there was dropped because the key is already required by the route check.

**Verification and limits:** tests/test_providers_fixes.py::test_cloud_block_routes_to_ollama_cloud_while_xai_model_is_active, ::test_local_block_routes_to_local_host_while_ollama_cloud_is_active and ::test_uses_ollama_cloud_for_active_model_is_unchanged. All fail before and pass after.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Route by the model that is actually being called, and test a block model that differs from the active one.

## 2026-09-23: Plain-Named Cloud Block Models Went To The Local Host

**Symptom and cause:** algo_cli/model_routing.py:81 - an agent-block model with a plain name (e.g. qwen3-coder:480b) went to the local cfg.host in direct Ollama Cloud mode

**Repair:** For a block model that is not the active model and not xAI or ChatGPT, uses_ollama_cloud now uses the same test as the active model's Ollama route: cfg.cloud and OLLAMA_API_KEY. It no longer requires the name to end in :cloud or -cloud. An Ollama block still goes to Ollama Cloud while an xAI or ChatGPT model is active, which was the original purpose of the model parameter. The docstring now explains why the name is not checked.

**Verification and limits:** Replaced test_local_block_routes_to_local_host_while_ollama_cloud_is_active, which assumed a plain name means local; that assumption is wrong in direct cloud mode. New test_unsuffixed_block_routes_to_ollama_cloud_in_direct_cloud_mode: Config(model='gpt-oss:120b', cloud=True), block model 'qwen3-coder:480b' goes to https://ollama.com and gets the same route as the active model. New test_cloud_suffixed_block_uses_local_daemon_when_direct_cloud_is_off: with cfg.cloud=False, a -cloud block uses the local daemon. Kept test_cloud_block_routes_to_ollama_cloud_while_xai_model_is_active.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Keep block routing identical to active-model routing unless a test names the difference.

## 2026-09-23: Env-File xAI Key Silently Overrode The Shell

**Symptom and cause:** xai_auth.py:94 - with load_runtime_env(override=True), a stale XAI_API_KEY in ~/.algo_cli/env silently overrides a key exported in the shell

**Repair:** I took the spec's alternative fix, because the precedence is intentional and repo-wide: main.py:4959 and 20+ other call sites in files I do not own also use override=True, including at startup. Changing the default in xai_auth alone would not stop the file value from overriding the shell. auth_status() now returns api_key_source ('runtime_env_file' | 'environment' | None) without exposing the key. The require_api_key error now says a value saved in the Algo CLI env file takes precedence. The exact-dict assertion in tests/test_xai_auth.py was updated for the new field.

**Verification and limits:** tests/test_providers_fixes.py::test_xai_status_reports_env_file_key_precedence, ::test_xai_status_reports_environment_key_source and ::test_require_api_key_explains_env_file_precedence. All fail before and pass after.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Report which source supplied a credential whenever precedence can surprise the user.

## 2026-09-23: Tool Arguments Were Parsed As Rich Markup

**Symptom and cause:** display.py:791 show_tool_call used raw tool args inside Rich markup, so 'ls [/tmp]' raised MarkupError after the assistant tool_calls message was already stored, and 'd[key]' was silently cut

**Repair:** show_tool_call now builds the line with Text.assemble. The glyph, name and key are styled and each value is appended as plain text. The JSON sink path is unchanged.

**Verification and limits:** tests/test_display_fixes.py::test_show_tool_call_keeps_bracket_arguments_literal (fails on HEAD with MarkupError, passes now). Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Never interpolate tool, model or file text into Rich markup; build Text objects.

## 2026-09-23: Tool Output Previews Dropped Bracketed Text

**Symptom and cause:** display.py:815 show_tool_result put each preview line inside '[muted]{line}[/]' markup, so 'd[key]' showed as 'd' and '[/tmp]' crashed the turn

**Repair:** The header and preview lines are now Text objects (style muted / success / error / bold) instead of markup f-strings

**Verification and limits:** tests/test_display_fixes.py::test_show_tool_result_preview_keeps_brackets. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Test display helpers with bracketed code such as d[key] and closing-tag lookalikes.

## 2026-09-23: Literal Markup Tags In The Thinking Panel

**Symptom and cause:** UI proposal u6: thinking panel that follows the tail (also fixes an existing bug where the literal text '[muted]... truncated[/]' appeared, because the markup sat inside a Text)

**Repair:** While streaming, _thinking_renderable shows the last 1200 characters under a muted '... N earlier chars' note. The final panel keeps the opening text plus a muted '... truncated, ~N tokens total' note, both built as styled Text.

**Verification and limits:** tests/test_display_fixes.py::test_live_thinking_panel_follows_tail, ::test_final_thinking_panel_truncation_note_is_styled_not_markup (existing test_display thinking tests still pass). Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Text() never parses markup; use styled Text segments instead of tags inside Text.

## 2026-09-23: Code-RAG Failed After An Embedding Width Change

**Symptom and cause:** code_rag.py:781: Code-RAG embeddings were keyed only by model name, so a change in embedding width made retrieve() raise a numpy matmul ValueError on every turn

**Repair:** ensure_embeddings() now takes a dimensions= argument and counts a chunk as pending when the model, the vector width or the embedder identity differs (the new _embedding_matches helper, which works like harness._embedding_matches). Each chunk now stores embedding_dimensions and embedding_identity. retrieve() resolves the identity once per turn, because a bound embedder's check probes the provider. It then embeds the query, calls a shared _ensure_embeddings with the query's width, and keeps only candidates of that width and identity; if the identity is unavailable it returns []. _reuse_content_embeddings copies the width and identity fields as well. The one-time user notice in main.py was NOT done because I don't own main.py.

**Verification and limits:** tests/test_rag_fixes.py::test_code_rag_reembeds_after_embedding_width_change (before the fix: ValueError 'size 4 is different from 8'), test_code_rag_reembeds_when_embedding_identity_changes (before the fix: KeyError embedding_identity). Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Bind stored vectors to model, width and embedder identity, not model name alone.

## 2026-09-23: Legacy Code-RAG Chunks Vanished After Upgrade

**Symptom and cause:** algo_cli/code_rag.py:890. After an upgrade, retrieve() drops chunks from older indexes that have no embedding_identity, so a bound embedder only sees the chunks re-embedded so far (at most EMBED_PER_TURN_CAP per turn)

**Repair:** Added a keyword-only allow_legacy flag to _embedding_matches. When it is set, a chunk with no 'embedding_identity' key still counts as a match if its model and vector width match. retrieve() passes allow_legacy=True when it picks candidates, so the whole legacy index stays searchable during migration. _ensure_embeddings still uses the strict match, so legacy chunks keep being re-embedded and tagged in the background, EMBED_PER_TURN_CAP per turn. Chunks tagged with a different identity are still excluded, so the protection against an identity change is kept.

**Verification and limits:** Added tests/test_rag_fixes.py::test_code_rag_keeps_legacy_unbound_chunks_retrievable_during_identity_migration. It builds 10 chunks with an unbound embedder, sets the cap to 3 and runs a bound embedder (sha256 identity). It checks that all 10 chunks come back as hits and exactly 3 get the identity. It then checks that chunks tagged with a different identity return nothing. The test fails when retrieve() uses allow_legacy=False and passes with the fix.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Accept unbound legacy records that still match model and width during migration.

## 2026-09-23: Deleted Files Stayed In The Code-RAG Repo Map

**Symptom and cause:** code_rag.py:747: when the only change was a deleted file, the old project graph was reused, so the repo map still ranked the deleted file

**Repair:** build_or_update_index now reuses prior_structural only when every file was reused and new_files.keys() == old_files.keys()

**Verification and limits:** tests/test_rag_fixes.py::test_code_rag_repo_map_drops_deleted_file (before the fix: b.py was still in the structural snapshot). Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Reuse a derived graph only when the file set is unchanged, including deletions.

## 2026-09-23: Future-Dated Sources Forced Endless Harness Rebuilds

**Symptom and cause:** harness.py:1511: a source file dated in the future made the harness index stale permanently, so every load rebuilt and rewrote it

**Repair:** Added _record_signature_matches(record, stat). _source_watermark_ns now skips an indexed record's path when its current size and mtime_ns match the record's stored file_size and file_mtime_ns, because that file is already in the index. Changed or new files still raise the watermark. This also covers the source-change guard in embed_index_records.

**Verification and limits:** tests/test_rag_fixes.py::test_future_dated_indexed_source_does_not_keep_index_stale (before the fix: index_is_stale() was True straight after a matching index; it also checks that an edit to a future-dated file is still detected). Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Compare stored size and mtime signatures instead of a global newest-mtime watermark.

## 2026-09-23: Tool Failures Were Labeled As Worked

**Symptom and cause:** nathan_runtime.py:1195 classify_tool_status labels 'Error <verb>ing ...' tool failures (Error writing/reading/listing/searching/running/fetching/searching web, etc.) as 'worked'

**Repair:** Added _TOOL_ERROR_PREFIX_RE, which matches 'error (reading|writing|listing|searching|running|fetching|extracting|rendering|generating|executing|pulling|deleting|creating|copying|showing) ...: ', and checked it right after the existing 'error:' prefix check. The verb list stays tight so file content such as 'Error handling ...' or 'error rates ...' is still classified 'worked'.

**Verification and limits:** tests/test_tools_fixes.py::test_classify_tool_status_marks_verb_prefixed_tool_errors_failed (9 cases, all fail on HEAD) plus test_classify_tool_status_keeps_ordinary_error_text_worked (guard cases). Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Classify tool results by the exact error prefixes tools emit, with a test per prefix.

## 2026-09-23: Error-Like File Content Was Labeled As A Failure

**Symptom and cause:** nathan_runtime.py:1202 _TOOL_ERROR_PREFIX_RE marks raw read_file content and exit-0 run_shell output starting 'Error <verb>ing ...: ' as failed

**Repair:** The regex now requires an absolute path target (/, X:\ or \\) for 'reading|writing|listing'. Every built-in file tool reports the resolved absolute path, so a line like 'Error reading sensor 3: timeout' is no longer treated as a tool error. classify_tool_status now computes the [exit code: N] matches first and skips the prefix check whenever an exit code is present, so shell output is judged only by its exit code. Genuine errors such as 'Error reading /x: ...', 'Error reading C:\x.txt: ...', 'Error running command: ...' and 'Error searching: ...' are still classified as failed.

**Verification and limits:** tests/test_tools_fixes.py::test_classify_tool_status_keeps_raw_error_like_output_worked covers three cases: read_file multi-line content, unnamed single-line content, and run_shell with exit code 0. tests/test_tools_fixes.py::test_classify_tool_status_uses_exit_code_for_error_like_shell_output checks that exit code 1 still gives failed and that a Windows-path read error gives failed. The existing verb-prefixed failure tests still pass.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Anchor failure detection to tool-emitted shapes (absolute path targets), not any leading 'Error'.

## 2026-09-23: Partial ripgrep Errors Discarded All Matches

**Symptom and cause:** tools.py:1531 / search_execution.py:141 search_files discards every rg match when rg exits 2 on a partial error such as an unreadable subfolder

**Repair:** When rg exits with a code above 1 and stdout has matches, search_files now returns the matches followed by '[partial: search reported N error(s); first: <first stderr line>]'. 'Error searching:' is kept for a nonzero exit with no stdout. A stderr overflow alone no longer turns the result into an error.

**Verification and limits:** tests/test_tools_fixes.py::test_search_files_keeps_rg_matches_when_rg_reports_partial_errors (stubbed) and ::test_search_files_real_rg_with_unreadable_subfolder_returns_matches (real rg with a chmod 000 folder, skipped on Windows, as root or without rg). Both fail on HEAD.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Treat ripgrep exit 2 with stdout as partial success and say so.

## 2026-09-23: Large stderr Stopped Searches Early

**Symptom and cause:** search_execution.py:141 a 4 KiB stderr cap ends and kills the search, so many permission errors stop it early

**Repair:** _Capture gained drain, drain_limit (1 MiB) and discarded fields plus a stopped property. The stderr capture keeps reading and discarding output past its 4 KiB cap, and the wait loop breaks only on stopped or error. The stdout cap and the deadline still end the search, and an unbounded stderr writer still stops at the 1 MiB drain limit, so test_process_capture_stops_an_unbounded_writer[stderr] still passes.

**Verification and limits:** tests/test_tools_fixes.py::test_run_search_process_drains_large_stderr_without_ending_search (about 105 KB of stderr, then a stdout match; fails on HEAD). Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Cap what is kept, not what is read; drain pipes past the retention cap.

## 2026-09-23: Python Search Fallback Ignored Path Globs

**Symptom and cause:** search_execution.py:189 the Python fallback matches globs against the file name only, so '**/*.py', 'dir/*.py' and '!*.md' return 'No matches.'

**Repair:** Removed fnmatch and added a stdlib glob_matcher/_glob_regex that follows ripgrep's rules: a glob without '/' matches the file name, a glob with '/' matches the path relative to the search root, a leading '!' negates, and '**/', '**', '*', '?', [..] and {a,b} are supported. This works under the child's -I -S flags, where wcmatch is unavailable.

**Verification and limits:** tests/test_tools_fixes.py::test_search_files_python_fallback_honors_rg_style_globs (**/*.py, pkg/*.py, !*.md, *.{py,txt} with rg absent) and ::test_glob_matcher_matches_ripgrep_semantics. Both fail on HEAD.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Match fallback globs with ripgrep's rules and test the fallback separately from rg.

## 2026-09-23: Windows Fallback Globs Became Case-Sensitive

**Symptom and cause:** search_execution.py:235 glob_matcher became case-sensitive on Windows, which narrows the rg-less fallback compared with the old fnmatch/normcase behaviour

**Repair:** glob_matcher now compiles with re.IGNORECASE when os.name == 'nt'. This restores the earlier Windows case-insensitive behaviour. POSIX stays case-sensitive, matching rg.

**Verification and limits:** tests/test_tools_fixes.py::test_glob_matcher_case_sensitivity_follows_platform monkeypatches os.name. On 'nt', '*.py' matches 'SETUP.PY' and 'docs/*.md' matches 'DOCS/README.MD'. On 'posix', '*.py' does not match 'SETUP.PY'.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Preserve platform filesystem case rules when replacing a matcher.

## 2026-09-23: run_shell Stripped Significant Leading Whitespace

**Symptom and cause:** tools.py:1651 run_shell .strip() removes significant leading whitespace from the first output line (git status --short ' M' becomes 'M ')

**Repair:** stdout and stderr now have only leading newlines and trailing whitespace removed (.lstrip('\r\n').rstrip()), so leading spaces are kept.

**Verification and limits:** tests/test_tools_fixes.py::test_run_shell_preserves_leading_whitespace_of_first_line (POSIX only; fails on HEAD). Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Trim only framing newlines and trailing space from command output.

## 2026-09-23: One-Shot Mode Could End Without A done Event

**Symptom and cause:** oliver_oneshot.py:444 cfg.save() in finally raises (memory config needs repair) so no 'done' event is written

**Repair:** Wrapped cfg.save() in the finally block in try/except. A failure now sends sink.error('Config save failed: ...'), so the run reports status partial (or stays failed) and sink.done() is always written with exit code 2.

**Verification and limits:** tests/test_pipeline_fixes.py::test_oneshot_emits_done_when_config_save_refuses. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Terminal protocol events belong outside anything in a finally block that can raise.

## 2026-09-23: Failed Agent Blocks Stayed In Running State

**Symptom and cause:** agent_pipeline.py:681 a model stream exception leaves block.status 'running'

**Repair:** The except Exception branch around block_client.chat now sets status='failed', status_code='model_error' and status_reason='<Type>: <msg>' before re-raising. The completion panel and thread records then show a failed block.

**Verification and limits:** tests/test_pipeline_fixes.py::test_run_agent_block_marks_model_stream_failure_as_failed. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Set a terminal status before re-raising from any block execution path.

## 2026-09-23: Ordinary /agent Tasks Were Taken As Thread Commands

**Symptom and cause:** agent_pipeline.py:3207 tasks starting with show/switch/resume/fork are hijacked as thread commands; error shows stray quotes

**Repair:** A thread command now needs a hex thread ref (4-64 chars, the same format as the uuid-hex ids). show/switch also need that ref to be the only token. Anything else runs as a normal /agent task. KeyError messages are built from exc.args[0] through _key_error_message.

**Verification and limits:** tests/test_pipeline_fixes.py::test_plain_language_task_starting_with_thread_verb_runs_as_task[show|switch|resume|fork], ::test_unknown_thread_error_has_no_stray_quotes. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Require an explicit reference before treating a verb-led sentence as a command.

## 2026-09-23: Short Thread References Stopped Resolving

**Symptom and cause:** agent_pipeline.py:3253 thread commands required a 4-64 char hex ref, so short prefixes (show ab, resume a1b, fork 9f fix it) and mistyped refs (resume abcx) started a full pipeline

**Repair:** _THREAD_REF_RE now accepts 1-64 hex chars. is_thread_command is true when the argument is a single token for any verb, so a lone ref, even a mistyped non-hex one, goes to resolve_thread and gets 'Unknown agent thread'. It is also true for resume/fork when a hex ref is followed by task text. Multi-word plain-language tasks whose first word is not hex (for example 'show the failing tests') still run as tasks.

**Verification and limits:** tests/test_pipeline_fixes.py::test_short_and_mistyped_thread_refs_resolve_instead_of_running_task, parametrized over show ab / switch a1 / resume a1b / fork 9f fix it / resume abcx. It asserts resolve_thread got the ref, the error is 'Unknown agent thread' and no pipeline started. The existing plain-language parametrized test still passes.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Keep command detection as permissive as the resolver it feeds.

## 2026-09-23: Apostrophes Dropped /agent Options

**Symptom and cause:** agent_pipeline.py:1175 shlex parsing: an apostrophe drops --pipeline, quotes are stripped, and team fails with 'No closing quotation'

**Repair:** parse_agent_invocation_checked and parse_agent_team_invocation now read only the leading --pipeline/--roles option tokens (a regex tokenizer that also handles quoted values). The task body is kept raw, with outer quotes removed only when the whole task is one quoted string, so existing tests still pass. resume/fork also stopped using shlex: --same-worktree is removed by regex. The unused shlex import was dropped.

**Verification and limits:** tests/test_pipeline_fixes.py::test_pipeline_flag_survives_apostrophes_and_keeps_inner_quotes, ::test_team_task_with_apostrophe_is_accepted, ::test_resume_task_with_apostrophe_is_accepted. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Do not shell-tokenize free text; parse only leading option tokens.

## 2026-09-23: Trailing --roles Options Were Ignored

**Symptom and cause:** agent_pipeline.py:1162 parse_agent_team_invocation dropped trailing or mid-task --roles options (they stayed in the task text and default roles were used)

**Repair:** After the leading-option loop, _TRAILING_ROLES_RE takes --roles VALUE / --roles=VALUE (quoted or bare) from anywhere in the rest of the text and removes it, keeping the last one found. A --roles left with no value is a usage error (_BARE_ROLES_RE). The task text keeps its apostrophes and quotes.

**Verification and limits:** tests/test_pipeline_fixes.py::test_team_roles_option_is_parsed_anywhere (trailing, trailing with =, and mid-task) and ::test_team_trailing_roles_without_value_is_usage_error.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Test options in every documented position after changing a parser.

## 2026-09-23: Team Cancellation Waited For Every Specialist

**Symptom and cause:** agent_pipeline.py:2924 Ctrl+C in /agent team blocks until running specialists finish, and they can overwrite the cancelled records

**Repair:** The ThreadPoolExecutor is now managed by hand. On an interrupt it sets a shared threading.Event, attached to each member_cfg as _algo_team_cancellation, and calls shutdown(wait=False, cancel_futures=True). run_agent_block checks the event at every model round and every stream chunk (_raise_if_team_cancelled). _run_contract_bound_specialist checks it again after the block and before persisting terminal thread records, so a running specialist stops and does not overwrite the 'cancelled' records. Remaining gap: a specialist blocked in a model call only notices the event at its next chunk or round, and there is a small window if it is already inside a record write.

**Verification and limits:** tests/test_pipeline_fixes.py::test_team_interrupt_returns_without_waiting_for_running_specialists. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Give cooperative workers a cancellation signal and test cancel latency.

## 2026-09-23: A Helper Displaced The delegated_scope Decorator

**Symptom and cause:** agent_pipeline.py:242 @delegated_scope() moved onto _raise_if_team_cancelled, so run_agent_block no longer ran in the delegated scope (children, including team specialists on ThreadPoolExecutor workers, could inherit parent YOLO)

**Repair:** Put @delegated_scope() back directly above def run_agent_block. _raise_if_team_cancelled is now undecorated.

**Verification and limits:** tests/test_pipeline_fixes.py::test_run_agent_block_runs_in_delegated_scope_on_worker_threads calls run_agent_block on a ThreadPoolExecutor worker, spies on tool_policy.compute_policy and checks that session_mode._DELEGATED is True inside the call and False afterwards.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Keep decorators attached to the function they wrap when inserting helpers; test the scope on worker threads.

## 2026-09-23: Unreadable memory.json Could Be Overwritten With One Fact

**Symptom and cause:** config.py:2098 (high): an unreadable memory.json (0664, symlink, hardlink, corrupt or non-list) loaded as [], so the next /remember, /forget or reconcile replaced every stored fact

**Repair:** Added config._load_memory_facts_for_update(), which uses a sentinel default and raises the new MemoryFileUnreadableError(OSError) when the file exists but can't be used, so the write never happens. Config.remember_fact, reconcile_memory_facts and forget_memory_index now use it. Config.load sets a new non-persisted field, memory_load_error ('unreadable' or 'not_a_list'), and save() drops it. In julia_memory_runtime, _latest_legacy_facts, _remove_legacy_fact and remember_fact turn the error into MemorySystemError, so /remember and the remember tool show a clean error, and the catalog insert is rolled back or never made. /memory home now starts with a WARNING line, and /memory doctor reports ready=false plus memory_file_error.

**Verification and limits:** tests/test_memory_fixes.py: test_corrupt_memory_file_blocks_remember_instead_of_wiping_it, test_group_writable_memory_file_is_reported_and_preserved (POSIX only), test_non_list_memory_file_is_not_replaced, test_memory_home_and_doctor_warn_when_memory_file_is_unreadable, test_memory_load_error_is_not_persisted_to_config, test_missing_memory_file_still_accepts_first_fact. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Refuse writes when the prior state cannot be read; never treat unreadable as empty.

## 2026-09-23: Blank memory.json Was Treated As Unreadable

**Symptom and cause:** config.py:2112 a zero-byte memory.json is treated as unreadable

**Repair:** Added _memory_file_is_blank(). It reads through the same guarded _state_descriptor_payload, and an unsafe file returns False. A blank or whitespace-only memory.json now counts as an empty list in _load_memory_facts_for_update and does not set memory_load_error in Config.load. Unsafe, symlinked, corrupt or non-list files still fail closed.

**Verification and limits:** tests/test_memory_fixes.py::test_blank_memory_file_is_treated_as_empty_list[empty|whitespace]. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Distinguish empty from unreadable explicitly in state loaders.

## 2026-09-23: Memory Load Warning Persisted After Repair

**Symptom and cause:** julia_memory_runtime.py:1688 memory_load_error is never cleared after repair

**Repair:** memory_load_error is reset to '' after each successful locked load-and-write: Config.remember_fact, reconcile_memory_facts and forget_memory_index in config.py, and _remove_legacy_fact in julia_memory_runtime.py

**Verification and limits:** tests/test_memory_fixes.py::test_repaired_memory_file_clears_load_warning_after_successful_write. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Clear error state after the next successful locked load-and-write.

## 2026-09-23: One Invalid Legacy Fact Broke /remember And Recall

**Symptom and cause:** julia_memory_runtime.py:709 (medium): one legacy fact that is too long or contains a control character broke every /remember and turned off recall

**Repair:** sync_legacy_facts now catches MemorySystemError per fact, skips the bad one and returns a 'skipped' count. The legacy list itself is left as is. doctor() gains invalid_legacy_facts, and home_text (now built from a list of lines) shows 'Skipped N stored fact(s)...' with cleanup guidance.

**Verification and limits:** tests/test_memory_fixes.py: test_invalid_legacy_fact_does_not_block_remember[oversized|control-char], test_sync_legacy_facts_counts_skipped_and_doctor_reports_them. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Validate imported records individually and report skips instead of failing the batch.

## 2026-09-23: Paragraph Lessons Produced No Index Chunks

**Symptom and cause:** identity.py:282 (medium): the lessons chunker split only on '## ', so paragraph lessons gave 0 chunks, and short /lesson entries under 30 characters were dropped

**Repair:** _chunk_lessons now splits text before the first heading on blank lines, drops '# ' title lines and HTML comments, and keeps a headed section whenever its body is non-empty. A heading-only section still uses LESSON_MIN_CHARS. I did not follow the fix sketch's 'measure LESSON_MIN_CHARS on the body': the 'Use uv' body is only 6 characters, so that would still drop it.

**Verification and limits:** tests/test_memory_fixes.py: test_paragraph_lessons_without_headings_are_chunked, test_short_appended_lesson_is_kept, test_template_only_lessons_file_has_no_chunks, test_paragraph_lessons_reach_retrieval_index. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Chunk the documented template format, not only the heading form.

## 2026-09-23: Complaints Were Captured As Standing Rules

**Symptom and cause:** julia_memory_candidates.py:75 (medium): complaints and reported speech such as 'You always forget...' and 'I never said...' were accepted as standing-rule memories

**Repair:** Added _NON_DIRECTIVE_STANDING_RE. It rejects I/we/you + (should) always/never + a past-tense verb (with exceptions for need, proceed, succeed and similar words) or a reporting verb, and 'you always/never forget/ignore/miss/skip/break/fail/overlook/read...'. evaluate_candidate returns reason 'not_directive' for standing_rule candidates that match. Directive forms stay eligible, e.g. 'We never use pip directly', 'Always run...', 'You should always ask...' and 'We always need...'.

**Verification and limits:** tests/test_memory_fixes.py: test_non_directive_always_never_sentences_are_not_eligible (4 cases), test_directive_standing_rules_stay_eligible (4 guard cases). Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Reject past-tense complaints and reported speech before admitting durable rules.

## 2026-09-23: Valid Directives Were Rejected As Complaints

**Symptom and cause:** julia_memory_candidates.py:85 regex rejects 'should always tell/say' and 'red-team' directives

**Repair:** _NON_DIRECTIVE_STANDING_RE no longer accepts an optional 'should' (a 'should' sentence is always an instruction). Added (?!-) after the verb group so hyphenated words such as 'red-team' do not match the [a-z]+ed branch.

**Verification and limits:** tests/test_memory_fixes.py::test_directive_standing_rules_stay_eligible now also covers 'You should always tell me before pushing to main.', 'You should always say which files...', 'We should never tell customers...' and 'You should always red-team new prompts...'. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Pair every new rejection pattern with positive directive fixtures.

## 2026-09-23: A Team Norm Was Rejected As A Complaint

**Symptom and cause:** julia_memory_candidates.py:87 'read' in the complaint branch rejects the team norm 'You always read CLAUDE.md...'

**Repair:** Removed 'read' from the always/never complaint list. Added a separate '^you\s+never\s+read\b' branch so the existing complaint case 'You never read the file before editing it.' is still rejected.

**Verification and limits:** test_directive_standing_rules_stay_eligible now covers 'You always read CLAUDE.md before editing files in this repo.'; the existing non-directive test still passes. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Keep complaint patterns narrow and test ordinary standing rules.

## 2026-09-23: Compaction Used A Lossy Summary Silently

**Symptom and cause:** context_budget.py:663 (medium): when the summarizer failed, compaction silently used a lossy fallback summary

**Repair:** summarize_message_batch now marks its local fallback by returning FallbackSummary, a str subclass, so its signature and the existing monkeypatched fakes still work. maybe_compact_context stores str(summary) and, when the fallback was used, calls show_info with a notice that a lossy fallback summary was used (suppressed in JSON mode, as show_info already does). rebuild_context_summary returns that notice as its message. Compaction still goes ahead, so the context window does not overflow.

**Verification and limits:** tests/test_memory_fixes.py: test_summarizer_failure_returns_marked_fallback_summary, test_fallback_compaction_warns_user, test_fallback_manual_rebuild_reports_lossy_summary. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Mark fallback results in the type and tell the user when information was dropped.

## 2026-09-23: Footer Showed Stale Safety State After A Toggle

**Symptom and cause:** main.py:505 - the footer and rprompt showed stale safe/auto/theme/cwd state after a toggle made within the 2 s refresh throttle

**Repair:** build_status_toolbar and format_status_toolbar_plain now read cfg.safe_mode and cfg.auto_approve_active directly. build_status_rprompt reads cwd, theme and memory count directly from cfg. oliver_slash_dispatch.handle_command now calls refresh_after_model_change (a forced refresh_runtime_status plus invalidate_prompt_toolbar) after /safe, /auto, /theme, /cd, /mode, /clear and /policy, through the new _STATUS_REFRESH_COMMANDS set.

**Verification and limits:** tests/test_repl_fixes.py: test_footer_shows_safety_toggle_inside_refresh_throttle, test_rprompt_reads_theme_and_cwd_live, test_state_changing_slash_commands_force_status_refresh[5 commands], test_read_only_slash_command_does_not_force_refresh (guard). tests/test_sticky_status.py::test_format_status_toolbar_plain_matches_key_chips now sets the flags on cfg instead of RUNTIME_STATUS, which is the new source of truth.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Render safety state from live config, not a throttled snapshot.

## 2026-09-23: Ctrl+C At The Prompt Exited With Typed Text

**Symptom and cause:** main.py:5221 - Ctrl+C at the input prompt exited the CLI even with a half-typed line

**Repair:** Added prompt_interrupt_action, PromptInterruptState, read_repl_input and _prompt_buffer_text to main.py; main()'s REPL loop now reads input through read_repl_input. Ctrl+C with text in the buffer clears the line. Ctrl+C on an empty line prints the muted hint 'Press Ctrl+C again or Ctrl+D to exit.', and a second Ctrl+C within 2 s (PROMPT_EXIT_CONFIRM_WINDOW_S) exits. Ctrl+D (EOFError) still exits immediately.

**Verification and limits:** tests/test_repl_fixes.py: test_prompt_interrupt_action[5 cases], test_ctrl_c_with_typed_text_clears_line_without_exiting, test_ctrl_c_on_empty_line_needs_second_press_to_exit, test_slow_second_ctrl_c_only_warns_again, test_ctrl_d_exits_immediately. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Make exit require an empty line and a confirming second interrupt.

## 2026-09-23: Ctrl+C Mid-Stream Dropped The Partial Answer

**Symptom and cause:** main.py:3896 - Ctrl+C mid-stream dropped the partial assistant text, leaving back-to-back user turns

**Repair:** agent_loop's stream try now has 'except KeyboardInterrupt'. When content_text is non-empty it appends {'role':'assistant','content': content_text + GENERATION_INTERRUPTED_MARKER}. It then sets exc.partial_output_kept, closes the stream if it has close(), and re-raises. The REPL prints generation_interrupted_message(exc) in the theme's 'warning' style, stating whether the partial response was kept, instead of the hard-coded '[yellow]Generation interrupted.'.

**Verification and limits:** tests/test_repl_fixes.py: test_ctrl_c_mid_stream_keeps_partial_answer_in_history, test_ctrl_c_before_any_text_reports_nothing_kept. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Persist what the user already saw before propagating an interrupt.

## 2026-09-23: Interrupt Message Misreported Earlier Output

**Symptom and cause:** algo_cli/main.py:3166 generation_interrupted_message said 'No response text was received.' for any KeyboardInterrupt without partial_output_kept, including an interrupt after an earlier round had already streamed text and saved it to history

**Repair:** The message now has three cases. partial_output_kept gives 'Partial response kept in the conversation.' A new no_response_text attribute gives 'No response text was received.' Anything else gives the neutral 'Generation interrupted.' agent_loop keeps a turn-level turn_text_received flag, set when a round's content is saved to history. The stream KeyboardInterrupt handler sets exc.no_response_text = not (content_text or turn_text_received), so the 'no text' message only appears when the whole turn produced no text. Other interrupts, such as a tool-dispatch cancellation or a bare KeyboardInterrupt, now print the neutral message, as they did before this diff.

**Verification and limits:** Added tests/test_repl_fixes.py::test_ctrl_c_after_earlier_round_text_does_not_claim_nothing_received, which reproduces the probe: round 1 returns text plus a list_directory call, round 2 raises KeyboardInterrupt before its first chunk. The test checks that the model was called twice, that the round-1 text is in history, and that the message is exactly 'Generation interrupted.' With the old code it would get 'No response text...'. Also changed the bare-KeyboardInterrupt assertion in test_ctrl_c_before_any_text_reports_nothing_kept to expect the neutral message. The first-round no-text case still asserts 'No response text'.. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Base user-facing messages on recorded state, not the absence of a flag.

## 2026-09-23: Model-Wait Spinner Misjudged Cloud Routes As Local

**Symptom and cause:** algo_cli/main.py:3880 model-wait spinner decides local from cfg.cloud alone, so a ':cloud' model via a signed-in local daemon shows 'loading <model>', and stale cfg.cloud=True without OLLAMA_API_KEY is shown as not local

**Repair:** Added the helper _model_wait_is_local(cfg) in main.py. It returns not (uses_ollama_cloud(cfg) or is_cloud_model_name(cfg.model) or routes_to_xai(cfg) or routes_to_chatgpt(cfg)). The spinner hook now calls model_wait_status(cfg.model, local=_model_wait_is_local(cfg)). The main.py edit is limited to the helper and the one-line hook change.

**Verification and limits:** tests/test_display_fixes.py::test_model_wait_local_flag_follows_actual_ollama_route checks four cases: gpt-oss:120b-cloud with cloud=False gives not local; qwen3 with stale cloud=True and no key gives local; qwen3 with cloud=False gives local; qwen3 with cloud=True and a key gives not local. Local test evidence only; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Derive local-versus-cloud from the same routing helpers the request uses.

## 2026-09-23: Cancelled Team Specialists Kept Running And Rewrote Status

**Symptom and cause:** review of the first cancellation fix found that Ctrl+C
on `/agent team` detached running specialists with `shutdown(wait=False)`, so
they kept using provider time, and a late worker could write `running` over a
child thread already recorded as `cancelled`. The regression test also relied
on a 1.5 s wall-clock bound and failed on hosted Windows at 2.05 s.

**Repair:** Ctrl+C sets the cancellation event first, then waits up to
`TEAM_CANCEL_GRACE_SECONDS` for running specialists and reports any still
running as detached. Specialist thread-record writes go through a team lock
that refuses writes after cancellation, so status can only move forward.

**Verification and limits:** event-driven tests cover cooperative
acknowledgement, a detached non-cooperative worker, a late write that must not
overwrite `cancelled`, and a second Ctrl+C during the lock wait (POSIX only);
a no-op lock reproduces the race. Hosted Windows results are recorded with the
release.

**Prevention:** cancellation tests should synchronize on events, not elapsed
time, and status persistence should be monotonic once cancelled.

## 2026-09-23: Memory Catalog Changed Before The Unreadable-File Check

**Symptom and cause:** with an unreadable `memory.json`, `/memory demote`,
`/memory archive` and pinned `/memory supersede` persisted their catalog change
and then reported that nothing changed, leaving a demoted, archived or
half-superseded record.

**Repair:** those commands run the guarded legacy read before any catalog
mutation, so an unreadable file stops the command with no change.

**Verification and limits:** a parametrized test corrupts `memory.json` and
checks the catalog is unchanged for demote, archive and supersede. Local only.

**Prevention:** run every precondition that can fail before the first durable
write in a multi-store command.

## 2026-09-23: Missing-Model Hint Suggested A Local Pull On Provider Routes

**Symptom and cause:** the new error hint suggested `ollama pull` for any 404
"not found", including direct Ollama Cloud, xAI and ChatGPT routes, where a
local pull cannot help.

**Repair:** the pull hint is limited to routes served by local Ollama
(including `:cloud` models through a signed-in local daemon); other routes are
told to check the model name or pick one with `/models`.

**Verification and limits:** tests cover local, direct-cloud and provider 404s.
Local only.

**Prevention:** derive user guidance from the same routing helpers the request
used.

## 2026-09-23: Hex English Words Were Taken As Thread References

**Symptom and cause:** `/agent resume add a regression test` looked up thread `add`; any all-hex word (`a`, `beef`, `decade`) could select a real thread by prefix and restore its workspace, because the earlier fix accepted 1-64 hex characters.

**Repair:** A reference followed by task words must contain a digit or exactly match an existing thread id; lone references still resolve for feedback.

**Verification and limits:** Tests cover all 16 reported words for resume and fork, digit prefixes, and exact all-letter ids. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Command detection over free text needs a signal English cannot produce, such as a digit.

## 2026-09-23: Schemeless Host Still Disabled Embedding Identity

**Symptom and cause:** `probe_ollama_identity` and the gateway upstream check required an `http` scheme, so `127.0.0.1:11434` produced no identity and bound retrieval silently returned nothing.

**Repair:** Both paths normalize the host with `normalize_ollama_host` before the loopback check.

**Verification and limits:** Tests cover schemeless loopback identity and gateway upstream, and remote hosts still refused. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Fix a normalization gap at every consumer of the value, not only the one that was reproduced.

## 2026-09-23: File Bodies Were Classified As Tool Failures

**Symptom and cause:** `classify_tool_status` sniffed content, so a file whose first line looked like `Error reading /...:` was recorded as failed; three callers also omitted the tool name.

**Repair:** read_file failures are recognized by the tool's own single-line error shape, and `/agent`, one-shot and program runs pass the tool name.

**Verification and limits:** Tests cover real errors, look-alike bodies, and each caller. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Classify by what the tool emitted, not by what the content resembles.

## 2026-09-23: Partial Searches Were Recorded As Success

**Symptom and cause:** Matches plus a trailing partial-search note classified as `worked`, so retry and the attempt ledger treated an incomplete search as complete.

**Repair:** Results carrying the partial-search note are classified as not successful while keeping the matches.

**Verification and limits:** A test classifies the partial note. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** A status that other code branches on must reflect the note the model reads.

## 2026-09-23: Malformed Globs Crashed The Search Fallback

**Symptom and cause:** The new glob-to-regex translation compiled unvalidated character classes, so `*[^]` raised `re.error`.

**Repair:** Invalid or unterminated classes match literally.

**Verification and limits:** A fuzz set of odd globs compiles without exceptions. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Translators from user syntax to regex need a malformed-input test set.

## 2026-09-23: Team Cancellation Did Not Stop Running Tools

**Symptom and cause:** After team Ctrl+C, a specialist already inside `run_shell` or `write_file` could still change the workspace.

**Repair:** `write_file` refuses after cancellation and `run_shell` terminates its subprocess when the team cancellation event is set.

**Verification and limits:** Tests cover both tools with and without cancellation. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Cancellation must reach the operations that mutate state, not only the model loop.

## 2026-09-23: Parallel Tool Batch Ignored Ctrl+C

**Symptom and cause:** After an interrupt the chat loop waited on every running tool future with no timeout.

**Repair:** Not-started futures are cancelled, running ones get a bounded grace, and unfinished calls are recorded as interrupted so tool calls stay paired.

**Verification and limits:** A hung future no longer blocks Ctrl+C and history stays well formed. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Every interrupt path needs a deadline.

## 2026-09-23: Rich Markup Holes Outside Tool Lines

**Symptom and cause:** `/diff` read the block role as a style, and the agent-block panel, `/help`, the memory table and runtime overview parsed untrusted text as markup (`[/tmp/x]` crashed, `d[key]` vanished).

**Repair:** Untrusted values are appended as plain Text across display.py and main.py; `Text.from_markup` is no longer used on them.

**Verification and limits:** Regression tests cover every fixed site; they fail on the previous source. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** After fixing one markup hole, audit the whole module for the same pattern.

## 2026-09-23: Existing Lesson Indexes Kept Old Chunks

**Symptom and cause:** The stale check ignored the index version, and v0.20.0 already wrote version 2, so upgraded installs kept pre-fix chunks.

**Repair:** The version was bumped and a mismatched or missing version rebuilds the index.

**Verification and limits:** Tests include an index written by the released version. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** When changing derived data, bump its version and test the upgrade from the published release.

## 2026-09-23: Lesson Comment Stripping Cut Paragraph Text

**Symptom and cause:** A regex deleted `<!-- ... -->` spans inside paragraphs, cutting text with nested markers.

**Repair:** Only the template's own full comment blocks are removed; paragraph text is kept whole.

**Verification and limits:** The reported paragraph is indexed intact. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Strip only the structure you own.

## 2026-09-23: Memory Filter Exceptions And First-Person Complaints

**Symptom and cause:** `You always needed a backup...` was rejected despite the documented exception, and `I always forget to run the tests` was stored.

**Repair:** The -ed exception is limited to the intended verbs, and first-person complaints are rejected like second-person ones.

**Verification and limits:** A table of accepted rules and rejected complaints covers both directions. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Keep filter changes paired with positive and negative fixtures.

## 2026-09-23: New Files Were Invisible To Code-RAG For 15 Seconds

**Symptom and cause:** The in-memory scan cache checked only files already indexed, so a new file stayed invisible until the cache expired.

**Repair:** The freshness check also compares recorded directory signatures, so additions and removals trigger a rescan.

**Verification and limits:** Tests cover new files, nested and new directories, ignored directories and cache reuse. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** A freshness check must cover additions, not only changes to known entries.

## 2026-09-23: Thinking Panels Hid The Ending And Indentation

**Symptom and cause:** The settled panel showed only the first 1,200 characters, and the live tail stripped leading spaces.

**Repair:** The settled panel shows head, an omission marker and tail; the live window starts at a line boundary and keeps indentation.

**Verification and limits:** Tests check the ending marker and an indented final line. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Truncation should keep the part the reader needs, and never alter the kept text.

## 2026-09-23: Keychain Item Names Were Not Release-Blocked

**Symptom and cause:** The public-release scan blocked personal names but not local keychain service names used for companion credentials.

**Repair:** Those names are private markers in the scan of source and built artifacts.

**Verification and limits:** A regression test proves both names are flagged and generic labels are not. Local test evidence; hosted CI and publication are recorded in `docs/henry-release-0.20.1.md`.

**Prevention:** Treat credential locator names as private data, not only the secrets.

## 2026-09-23: Jev Readiness Check Was Denied In Every Mode

**Symptom and cause:** `jev_kernel_status` was curated as a no-approval read but scoped to PROVIDER and missing from the baseline actions, so it had no path to a grant: users could not approve it and yolo did not allow it.

**Repair:** It is scoped as a local RUNTIME read (it never contacts TypeSafe) and added to the baseline actions. `jev_question_contract` stays approval-gated.

**Verification and limits:** Tests cover the status call in interactive, auto and yolo modes and the unchanged contract gating. Local test evidence; hosted CI is recorded on the pull request.

**Prevention:** Every action declared as needing no approval must have a reachable grant; test that registry claims match runtime policy.

## 2026-09-23: Denials Did Not Say What Was Blocked Or How To Recover

**Symptom and cause:** Every missing-grant denial showed the same generic reason, with no target, missing scope, intent, or recovery step.

**Repair:** Missing-grant denials carry a typed explanation naming the action, target and missing scope, whether the block is intended policy or a setup gap, whether it is resolvable in this session, and the recovery step (for example `/cd`, starting from the target workspace, or `/mode yolo` for out-of-workspace reads).

**Verification and limits:** Tests assert the explanation fields for each denial kind. Local test evidence; hosted CI is recorded on the pull request.

**Prevention:** Every refusal should tell the operator what to change, without weakening the guard.

## 2026-09-23: Repeated Denied Calls Were Retried And Re-Prompted

**Symptom and cause:** Denied outcomes were recorded as never having run, so identical denied calls were dispatched again, and in interactive mode the user was asked again; the stall guard counted batches, so a denied call repeated next to successful reads never tripped it.

**Repair:** An identical denied call is skipped for the rest of the turn with a clear do-not-retry result and no new prompt. Blocked calls are counted per action and the run stops after three identical blocks, with a one-time recovery note when a batch mixes executed and blocked calls. Blocks last one turn only.

**Verification and limits:** Tests cover same-turn skipping, cross-turn retry, no second prompt, and the per-action stall stop. Local test evidence; hosted CI is recorded on the pull request.

**Prevention:** Count progress per action, and treat a denial as an outcome the next attempt must respect.

## 2026-09-23: Capability Search Missed Email And Returned Unrelated Tools

**Symptom and cause:** Gmail exists only as `/google` slash commands, which `action_search` never indexed; no vocabulary linked email to gmail; generic verbs such as read matched file tools; and an empty result said the capability was unavailable.

**Repair:** Slash-command capability groups are search candidates, email/mail/inbox expand to gmail/google, a relevance floor ignores generic verbs alone, and empty results say no match rather than unavailable. `available_actions` matches topic tokens and reports `match: none`.

**Verification and limits:** Tests reproduce 'check my email', 'read my email messages' and ordinary file-read prompts, including the default result limit. Local test evidence; hosted CI is recorded on the pull request.

**Prevention:** Search every surface a user can invoke, and distinguish no match from not supported.

## 2026-09-23: Jev Tool Text Did Not Say Jev Only Advises

**Symptom and cause:** The Jev status and contract tools described companion readiness but not that Jev returns advisory judgments only, so the model offered Jev for browsing or email.

**Repair:** The Jev tool descriptions state that it returns typed judgments and cannot browse, read mail or act, and name the executable routes, worded so they do not attract email searches.

**Verification and limits:** Tests check the wording and that email searches do not rank Jev tools. Local test evidence; hosted CI is recorded on the pull request.

**Prevention:** Tool descriptions must state what a tool cannot do when a nearby request would tempt its use.

## 2026-09-23: Embedding Backlog Had No Visible Cause

**Symptom and cause:** High-value harness records sat pending with no record of why the last embed pass did not run; the scheduler order was verified correct.

**Repair:** The last embed pass outcome and reason (ready, partial, failed, skipped because the host is not local or Ollama is unreachable) are persisted and shown in harness stats and the index quality recommendation.

**Verification and limits:** Tests cover each recorded outcome and the recommendation text. Local test evidence; hosted CI is recorded on the pull request.

**Prevention:** Record why background work was skipped, not only whether it ran.

## 2026-09-23: Cached Turn Denial Outlived The Authority That Produced It

**Symptom and cause:** After an outside-workspace read was denied, entering `/mode yolo` (one of the recoveries the denial names) did not let the same call run in that turn. The preflight returned ALLOW, but `find_failed_attempt` still returned the turn-level denial keyed only by call signature, so the dispatcher skipped it. A `/cd` did not reproduce this for path tools because `cwd` is already part of their signature.

**Repair:** Each cached turn denial now stores the authority context it was decided under: resolved workspace root, active session mode, approval mode, auto-approval and safe mode. A cached denial, including a declined approval, is reused only while that context is unchanged; otherwise the call is re-evaluated.

**Verification and limits:** `tests/test_reliability_authority.py` covers deny then YOLO in the same turn (fails before the fix), deny then `/cd` into the target, an unchanged context still skipping, and a declined approval re-prompting only after the context changes. Issued grants are not in the fingerprint because baseline and YOLO grants are minted per preflight. Local test evidence; hosted CI is recorded on the pull request.

**Prevention:** Bind a cached authority decision to the inputs that decided it, not only to the request.

## 2026-09-23: Discovery Showed Broken Examples And Hid Blocked Matches

**Symptom and cause:** Review of the discovery fix found that commands with required arguments were shown as executable examples without those arguments, `/google gmail-draft` was missing, documents were tokenized without the punctuation normalization used for queries, and a policy-filtered match was reported as no match.

**Repair:** Commands with required arguments show a usage template and their required arguments instead of an example; `gmail-draft` is indexed with draft vocabulary and still requires approval; documents are normalized like queries; policy-blocked matches are reported with their reason. Approval flags are computed per command, and alternatives such as `status|query TERM|reindex` are parsed as alternatives.

**Verification and limits:** Tests cover each case, including `x.com` queries and a protected-policy email query. Local test evidence; hosted CI is recorded on the pull request.

**Prevention:** Discovery output is an instruction to the model; every example it shows must be executable as written.

## 2026-09-23: Embed-Pass Status Described A Different Embedding Contract

**Symptom and cause:** After switching embedding model or dimensions, harness status still reported the previous contract's last embed pass.

**Repair:** Each recorded pass stores its model, dimensions and backend identity, and status labels a pass recorded for another contract as stale; an unverifiable identity is not treated as a mismatch.

**Verification and limits:** Tests cover a contract switch and the unknown-identity case. Local test evidence; hosted CI is recorded on the pull request.

**Prevention:** Status records must carry the configuration they describe.

## 2026-09-23: Unpainted Footer Vanished On Light Terminals And Colour Profile Edge Cases

**Symptom:** After the colour-profile slice, the footer and rprompt text (near-white in all seven dark themes) measured 1.07-1.45:1 on a white terminal background, which is macOS Terminal's default profile (`TERM=xterm-256color`, detected as 256 colours). At 16 colours the completion menu painted `bg:default`, so unselected entries sat unpainted over the scrollback, and fenced code under Rich's `ansi_dark` theme had no panel. On `TERM=dumb` or `TERM=unknown` terminals the UI rendered at truecolor, and `FORCE_COLOR=1` in a truecolor terminal dropped the UI to 16 colours.

**Cause:** Removing the bar background assumed the terminal background equals `Palette.bg`, and the contrast gate measured against that assumption. The ANSI palettes set `surface_alt="default"`. `display._profile_active` used Rich's `color_system is not None`, which is also `None` for dumb and unknown terminals, not only for pipes. `detect_color_profile` returned the `FORCE_COLOR` level before checking `COLORTERM` and `TERM`.

**Repair:** `tokens.prompt_toolkit_styles` paints the footer and rprompt on `surface` whenever it is a hex colour; the 16-colour palettes keep `surface="default"` (their `default` text reads on any background) and set `surface_alt="blue"`, with the menu text on `ansiwhite`/`ansigray`. `ui.markdown.PanelledAnsiSyntaxTheme` paints Rich's ANSI token map on `bright_black` (`ansi_light`: `white`). `display._terminal_takes_profile` uses `Console.is_terminal`. `FORCE_COLOR` is now a minimum over the terminal's own detection, as in supports-color.

**Verification:** New regressions in `tests/ui/test_ui_color_profile.py` (every visible footer and rprompt character painted at 256 and truecolor for every theme; ANSI and mono footers unpainted; 16-colour menu entries all painted with blue 44 and the selection on 104; 16-colour code lines inside a 100 panel while prose stays unpainted; `FORCE_COLOR` matrix rows; `_terminal_takes_profile` under `TERM=dumb`; a pseudo-terminal subprocess that reports `none`/`DEPTH_1_BIT` for `TERM=dumb` and `ansi16`/`DEPTH_4_BIT` for `TERM=unknown`). The contrast gate measures chips against their painted bar with both colours quantised. Local offline pytest only; no live terminal matrix was run.

**Prevention:** Never measure unpainted text against an assumed terminal background: either paint the surface or use the terminal's `default` colour. Tell pipes from terminals with `is_terminal`, not with the detected colour system.

## 2026-09-23: Footer Drew A Black Slab And Chrome Rendered At A Different Colour Depth From The Body

**Issue:** The bottom toolbar and rprompt painted `surface_alt`/`surface` backgrounds that read as a black block on any terminal whose background differed from the palette's. Rich picked its own colour depth (truecolor) while prompt_toolkit and `sticky_status` used `ColorDepth.from_env()` (8-bit by default), so body and footer colours disagreed. On 16-colour terminals Rich's quantisation of the hex palettes merged meanings: tokyo-night success and warning, catppuccin-mocha success and error, and nord success, error and info all landed on the same ANSI slot.

**Cause:** Two independent depth detections, painted bar backgrounds in `tokens.prompt_toolkit_styles`, and no palette designed for 16 colours or for `NO_COLOR`.

**Repair:** `algo_cli/ui/detect.py` detects one `ColorProfile` from the environment. `display.py` builds the console at that profile when stdout is a terminal and exposes `prompt_color_depth()` for `PromptSession` and `sticky_status`. `tokens.palette_for()` maps 16-colour terminals to `ansi-dark` (named slots with distinct hues for success, warning, error and info; `ansi-light` is defined for the appearance slice) and colour-off terminals to the attribute-only `MONO` palette, with the safety badges reversed. The footer and rprompt no longer set a background. `/theme` explains when the terminal's profile overrides the hex palettes.

**Verification:** `tests/ui/test_ui_color_profile.py` covers the detection matrix, Rich and prompt_toolkit emitting the same SGR encoding per profile, the sticky footer's depth, no background codes in the footer or rprompt for every theme and profile, distinct 16-colour meanings per theme after rendering, and no colour codes in the mono profile. The existing contrast gate now measures footer chips against the terminal background with only the foreground quantised. Local offline pytest only; no live terminal matrix was run.

**Prevention:** Configure every renderer from `display.active_color_profile()` instead of letting a library guess. When a test renders the same Rich `Style` at several colour systems in one process, give each run its own colour: Rich caches the SGR string on the interned `Style` regardless of colour system, so a 16-colour render otherwise leaks into a later truecolor one.

**Remaining limits:** The unpainted footer was reverted for hex palettes in the entry above. `PROMPT_TOOLKIT_COLOR_DEPTH` no longer overrides the session depth. Light palettes and appearance detection are the next slice.

## 2026-09-23: Theme Styles Were Silently Dropped And Assistant Output Ignored The Theme

**Symptom and cause:** The logo, banner title, error label, thinking text and section headings rendered unstyled in every theme. They used compound styles such as `"bold primary"`; Rich 15 cannot parse a theme name inside a compound style and drops the whole style without an error. Assistant Markdown used Rich defaults and a painted Monokai code block, several footer chips measured below 3:1 on their own bar (dracula muted 2.70, nord error 2.15 after 8-bit quantisation), the completion menu kept prompt_toolkit's light-grey defaults, redeye used red for brand, error and info alike, and `/reload` left the previous theme's footer style in place.

**Repair:** `algo_cli/ui/tokens.py` holds one palette table per theme and generates `display.THEME_COLORS`, `display.THEME_MAP` and the prompt_toolkit style. Semantic tokens carry their attributes (`brand.logo`, `heading`, `notice.error`, `thinking`), and 30 compound call sites now use them. Rich built-ins (`markdown.*`, `repr.*`, `rule.line`, `status.spinner`, `table.header`, `prompt.*`) are overridden per theme, and `display.themed_markdown()` uses a per-theme Pygments style. Footer chips are prompt_toolkit classes from the same table, and `main.apply_theme()` serves both `/theme` and `/reload`. Palettes were tuned to the contrast floors, identical tokens were split, and redeye error and info moved off red.

**Verification and limits:** `tests/ui/` checks that every theme defines every token and that each token parses. It also checks contrast floors against each palette's assumed dark background (text 7:1, muted and semantic colours 4.5:1, borders 3:1, footer chips 4.5:1 on their bars in truecolor and 8-bit), pairwise ΔE2000 of at least 20 between success, warning, error and brand, a lint that bans compound theme styles with a shrinking allow-list for raw colours, recorded renders of the banner, logo, error, thinking and Markdown in all seven themes, and the `/theme` and `/reload` style rebuild. These are local test results. Light terminals, 16-colour quantisation, and the colour-depth mismatch between Rich and prompt_toolkit remain open for later slices.

**Prevention:** Never compose attributes with a theme name at a call site. Add a token that carries the attributes, and let the lint and the completeness test keep the table whole.

## 2026-09-23: Themed Code Blocks Lost Their Panel And Some Tokens Fell Below Readable Contrast

**Symptom:** After the theme-token slice, fenced code blocks drew with `Syntax(background_color="default")`. On a light terminal the dark-theme token colours measured 1.07 to 2.4:1. The gruvbox `diff` lines were `#282828` on `#282828`, because the default background also replaced the red and green token backgrounds. dracula `Generic.Deleted` `#8b080b` measured 1.45:1, and nord comments `#616e87` measured 2.43:1.

**Confirmed cause:** Unpainting the panel put code-theme colours, which assume a dark background, on whatever background the terminal uses, and removed per-token backgrounds. The dracula and nord Pygments styles also ship tokens below any text floor, and the contrast gate never checked code-theme tokens.

**Repair:** `ThemedCodeBlock` paints the Pygments style's own background again. `ui.markdown.ReadableSyntaxTheme` moves any token colour below 4.5:1 against its effective background (token background, else the panel) toward white or black with `contrast.lift_to_floor`. Inline code and all other Markdown stay unpainted.

**Verification:** `tests/ui/test_ui_code_blocks.py` checks every token of every theme's code style against the floor. It also renders `diff` and Python fences in all seven themes and checks that each glyph has a painted background and meets 4.5:1 on it. The new tests fail against the previous renderer and also against a painted but unlifted renderer. These are local test results only.

**Prevention:** Any colour drawn by a third-party style belongs in the contrast gate, together with the background it is actually drawn on.

## 2026-09-23: Colour Profile Ignored The Env File And Late Windows VT Enablement

**Symptom (PR #74 review):** `NO_COLOR`, `COLORTERM` or `FORCE_COLOR` set in `~/.algo_cli/env` or `ALGO_CLI_ENV_FILE` had no effect on colour depth. A Windows console whose VT mode `_force_utf8_console` enabled at startup stayed at ANSI16.

**Confirmed cause:** `display.COLOR_PROFILE` and the shared Rich console were fixed when the module was imported. That happened before `main()` ran `_force_utf8_console()` and `load_runtime_env(override=True)`.

**Repair:** `display.refresh_color_profile()` runs detection again and re-probes the terminal and `legacy_windows`. It then updates the shared console in place, because other modules hold it by reference: it sets `legacy_windows`, the colour system and `no_color`, and pushes the base and active themes again at the new profile. `main()` calls it immediately after `load_runtime_env`. The prompt session and sticky footer already read `active_color_profile()` when they render, and they are created after that call. Import-time detection still gives tests and one-shot runs a safe provisional value.

**Verification:** `tests/ui/test_ui_startup_profile.py` runs `main()` with an env file that sets `NO_COLOR=1` and checks the NONE profile, a 1-bit prompt depth and `console.no_color`. Another test simulates enabling VT after import and expects ANSI16 to become truecolor, and a third checks that the active theme is re-applied. All three fail against the previous source. These are local test results; no Windows console was exercised.

**Prevention:** Anything derived from the environment must be read after startup environment setup, or refreshed at that point.

## 2026-09-23: Mono Prompt Style Used "dim", Which Older prompt_toolkit 3.0.x Rejects

**Symptom (PR #74 review):** The colour-off prompt_toolkit style set `dim`. The dependency floor is `prompt-toolkit>=3.0`, and on older versions in that range `Style.from_dict` raises. The PromptSession style and the sticky footer are then silently lost.

**Confirmed cause:** Wheels checked locally show that `Style.from_dict({"x": "dim"})` fails with "Wrong color format 'dim'" in 3.0.0, 3.0.36, 3.0.43, 3.0.47, 3.0.48, 3.0.50 and 3.0.51, and first succeeds in 3.0.52 (the locked version). `bold`, `italic`, `underline`, `reverse`, `noreverse` and `hidden` parse in all of those versions.

**Repair:** In the mono prompt_toolkit map, `dim` is replaced with `italic` (muted text and completion meta) and plain text (separators). The dependency floor is unchanged.

**Verification:** New tests in `tests/ui/test_ui_startup_profile.py` restrict every prompt_toolkit style string, for every palette and profile, to the attributes that 3.0.0 through 3.0.51 accept. They fail against the previous tokens. The Rich-side mono tokens still use `dim`, which Rich supports.

**Prevention:** A prompt_toolkit style attribute must parse at the declared dependency floor, not only at the locked version.

## 2026-09-24: Colour Codes Let A Token Past Session Command Redaction

**Symptom:** With `FORCE_COLOR` set, as in many developer shells and CI jobs, a `/google` error returned to the model through `session_command` contained `access_token=<value>` unredacted, while the Bearer token was redacted. The released v0.20.1 is affected.

**Confirmed cause:** The captured Rich output kept its colour codes. The secret pattern began with a word boundary, and the code ending in `m` directly before `access_token=` removed that boundary, so the value was never matched. Tests passed in CI because CI does not set `FORCE_COLOR`; the M8 focused suite exposed it in a shell that does.

**Repair:** `_captured_session_result` strips ANSI/VT sequences (7-bit and C1 CSI, OSC with BEL or ST, other escapes including charset designations) and stray control characters before redaction, and the secret and Bearer patterns no longer depend on a leading word boundary. Review found that stripping alone was unsafe: a stray ESC directly before a key was removed together with the key's first letter (`\x1bBearer` became `earer`), so redaction now runs both before and after normalization. `tests/conftest.py` clears host colour variables before `algo_cli` is imported so the suite renders the same in every terminal.

**Verification:** A forced-colour `session_command` regression test and a parametrized escape-sequence test fail before the change and pass after it; the full suite passes with and without `FORCE_COLOR=3`. Local macOS evidence; hosted CI is recorded on the pull request.

**Prevention:** Anything returned to a model is redacted, normalized to plain text, and redacted again; test redaction against decorated and malformed input, not only clean strings.

## 2026-09-26: A Cancelled Team Specialist Could Return To Running After The Lock Wait Timed Out

**Symptom:** After Ctrl+C on an Agent team run, `/agent threads` could show a specialist as `running` although it had stopped. Both child records were `cancelled` when the handler returned; one became `running` afterwards.

**Confirmed cause:** `_team_status_write` checks the cancellation event once, right after acquiring the team status lock, and the specialist's post-block `running` write captures its workspace while holding that lock. The cancellation handler waits at most `TEAM_CANCEL_GRACE_SECONDS` for the lock and then marks every child `cancelled` regardless of whether it got it. A specialist already inside the protected write had passed its check before cancellation was set, so its `running` write landed on top of the cancelled record once it resumed. The existing regression test paused just before the lock and could not see this ordering.

**Repair:** `agent_threads.update_thread` refuses (ValueError) to move a record whose stored status is terminal (`complete`, `partial`, `failed`, `cancelled`) back to `queued` or `running`; `begin_turn` remains the only way a finished thread starts again. Every pipeline caller already handles ValueError on that path. The lock and the cancellation checks are unchanged.

**Verification:** `tests/test_pipeline_fixes.py::test_specialist_paused_inside_locked_status_write_cannot_revive_cancelled_thread` holds a specialist inside the locked write, lets the grace period expire, releases it and joins the workers; it failed with `['cancelled', 'running']` before the change and passes after it. `tests/test_agent_threads.py::test_terminal_thread_status_is_not_replaced_by_late_in_progress_write` covers the store boundary directly. Focused suites (`test_agent_pipeline.py`, `test_agent_threads.py`, `test_agent_run_journal.py`, `test_pipeline_fixes.py`) and ruff pass, apart from `test_run_agent_block_nudges_then_completes_only_after_verifier`, which fails identically on the untouched release candidate in this environment and does not touch the thread store.

**Prevention:** Enforce terminal-state ordering where the record is written, not only in the callers' lock protocol; a lock wait with a timeout is not a guarantee that no writer remains inside.

## 2026-11-09: Protected Diagnostics And Native MLX Decision Compatibility

**Symptom and confirmed causes:** Discovery and YOLO guidance advertised shell
verification even where Continuum policy denies it. Protected slash diagnostics
had no narrow metadata route; encrypted/truncated program output lacked explicit
continuation guidance. Decision inspection assumed GGUF despite native MLX
System One support; admitting the supported format exposed a separate stale pin.

**Repair:** Add bounded public/runtime metadata diagnostics, exact read-only
slash forms, conditional verification discovery, explicit output visibility and
pagination, and decision-capability/format/runner/version checks for MLX. Retain
shell denials, protected bodies, static program arguments and digest checks.
Rebuild and activate a separate local wheel with the existing speech overlay and
rollback; refresh only the generated public lexical index.

**Executed verification:** A local audit record retains pre-fix failures and
the commands/results. Full pytest: 7,732 passed, 45 skipped, 71.35% branch-aware
coverage. Focused group: 342 passed, one skipped; staged installed regressions:
32 passed; required search backend: 74 passed. Ruff, 80-file mypy, compile,
locked dependency audit, wheel privacy and installed parity pass. Nathan passes
17 probes/31 workloads; M8 passes nine local metrics with five external blockers;
M9 accepts fresh bindings. Both actual launcher aliases pass scripted-provider
stall, productive-alternative and startup checks. All 1,614 preservation inputs
match at activation; later only the declared generated index changes (262 records).

**Live limitation:** Ollama client/server 0.40.15 served one public Clef-flash MLX
Choice/Noul/Score fixture in 11.446 seconds with valid typed semantics. The
additional resident-model preservation assertion failed: another resident model
disappeared from residency; eviction versus expiry is not established. Other resident local
services were unchanged, but this does not prove non-interference. Retain the failed receipt, keep the saved pin unchanged, and
defer promotion until a controlled resource window. No cold-load retry,
explicit unload, speech generation or settings change was performed.

**Prevention:** Test exact terminal state and Unicode pagination progress;
separate capability, compatibility, identity, inference and resource-preservation
gates. Metadata diagnostics are not execution or functional verification.
No watchdog, private catalog, original speech checkout or public release change.

## 2026-11-09: Whole-Codebase Bug Hunt (Runtime Paths, Tools, Retrieval, Library Modules)

**Scope:** Local candidate in `Algo-cli-bughunt-20261109` (base `8883022` plus the
qualified diagnostics patch). 28 code slices were audited by read-only subagents;
every accepted finding was reproduced first. Installed as a separate local runtime
on the owner's instruction (see "Local delivery" below); not committed or published.

**Symptoms and confirmed causes (fixed):**

- `edit_file`/`batch_edit` read with universal newlines and `errors="replace"`, then
  rewrote the whole file: CRLF files became LF and non-UTF-8 bytes became U+FFFD.
- The harness index was judged stale on every check when any source file was one
  `build_index` deliberately excludes (clipping notes, contract-mismatched skills):
  the excluded file never entered `indexed_paths`, so every load rebuilt and
  rewrote the index.
- The per-turn "Relevant References" block used `rec["snippet"]`, which lexical
  search results do not carry, so only titles reached the model.
- A local Ollama server that never became ready caused another `ollama serve`
  spawn and a 12 s wait on every prompt; the status footer also tried to start it.
  Model listing had no timeout; readiness probes let `HTTPException` escape.
- The completion gate accepted commands that run no tests as test verification
  (`cargo test --no-run`, `go test -n`, `make -n test`, `mvn -DskipTests`,
  `--passWithNoTests`, `gradle -x test`).
- Goal mode read the last assistant message after a turn; text the completion gate
  had withheld could mark the goal complete.
- A model with no reported context length re-ran the `ollama show` chain on every
  prompt; an explicit `/ctx 8192` was overridden by the adaptive profile; a
  `TypeError` inside a tool body was reported as a wrong-arguments error; a failed
  program step's unbounded output cut the result JSON mid-string.
- Task routing matched terms as substrings ("add" in "address"), so plain questions
  were routed as mutating code changes; `_REVIEW_RE` missed inflected forms.
- Smaller defects: `--version` printed `index vunknown`; a corrupt saved
  conversation was reported as missing; a corrupt thread store had no backup before
  rewrite; agent-block previews flattened Markdown; `/lessons` advertised a retired
  reindex; `x_search` failed on a string count after the search ran; doctor crashed
  on an invalid host port; Git evidence mishandled non-ASCII untracked names and
  repositories without commits; publish calls could block on a credential prompt;
  provider streams ignored in-band error events; Google Docs text extraction
  returned only the title; deep-link, egress-port and browser-service error
  handling; reasoning bridge, tree search, MCTS and reflexion scoring; and 23
  defects in `algo_cli/intelligence` library modules with no runtime caller.

**Repair:** Minimal local fixes per defect; refusals and integrity checks were not
loosened (egress port 0 is now rejected rather than defaulted). Regression tests
are in `tests/test_bughunt_*_20261109.py`.

**Executed verification:** 170 new tests in ten files; 136 fail when run against
the pre-change tree and all pass on the candidate (the rest are guards for
behaviour that must not change). On a non-editable install with source parity
(278 Python files, `sha256:6591e77b…3de1`): full pytest 7,902 passed, 45 skipped,
0 failed, 72.61% branch-aware coverage; Ruff, compile and the 79-file mypy contract
pass. Nathan passes 17 probes and 31 workloads; M8 reports nine local passes, five
external blockers and no failures (its first run failed only because the dev
environment was an editable install, which the parity step rejects); M9 accepts
the fresh bindings and still reports the external blockers. A later source edit
invalidates these results.

**Local delivery:** On the owner's instruction this candidate was installed as a
separate local runtime with a rollback launcher. Installed parity equals the
qualified digest; staged and normal-launcher console smokes (scripted loopback
provider, isolated configuration) match the previous runtime's shapes, and the
owner's preserved local inputs are byte-identical before and after. No live
provider or speech inference, daemon restart, index refresh or settings change
was made; sessions started before activation keep the old code until restarted.

**Follow-up repair, same day (`/ship commit --files` from a subdirectory):** Built on the
candidate above and installed locally the same day on the owner's instruction. *Symptom:* with the session
directory below the repository root, `--files src/x.py` failed with Git's
"pathspec did not match", and `--files y.py` staged `sub/y.py`, refused with
"Staging escaped the selected-file scope" and left that file staged.
`--files .` committed only the current directory while the scope check treated
it as the whole workspace. *Confirmed cause:* `git_publish._validated_paths`
resolves each path against the workspace root, but the pathspecs were
`:(literal)PATH`, which Git resolves against the process directory. A second
defect on the same line: the helper returns stderr when stdout is empty, so a
status that printed only "warning: could not open directory" counted as a
change. *Repair:* pathspecs are `:(top,literal)PATH` (the root itself is the
empty pattern, because a top-anchored `.` matches nothing); warning-only status
output counts as no changes; when a selected path has changes only relative to
the current directory the refusal names the root-relative path to use; `.` from
a subdirectory is refused with both alternatives named, rather than silently
widening to the whole workspace. *Verification:* `tests/test_bughunt_ship_files_20261109.py`
(11 tests; 7 fail on the pre-fix code, all pass now); with the two existing
publish test files 62 passed. On a non-editable install with parity
`sha256:183dcb4d…4d99`: full suite 7,913 passed, 45 skipped, 0 failed, 72.65%
coverage; Ruff, compile and the 79-file mypy contract pass (`git_publish.py`
is outside that contract and type-checks alone); Nathan 17 probes and 31
workloads; M8 nine local passes, five external blockers, no failures; M9
accepts the fresh bindings. No live Git remote, push or pull-request run.
*Remaining:* a refusal after staging (scrub or scope) still leaves the index
staged, as before; Git older than the `top` and `literal` pathspec magic is not
tested. *Local delivery:* installed as a further local runtime with rollback to the
previous one; installed parity equals the qualified digest, console smokes keep
their shapes, and the installed package committed a root-relative file from a
subdirectory of a throwaway repository and refused the two ambiguous forms with
nothing staged. No live provider, speech or remote Git run.

**Not fixed (reported to the owner):** lessons are never inlined in
non-Continuum mode (design decision needed); seven memory-CLI subprocess calls per
turn with Continuum on; token-refresh network failures reported as "not
authenticated"; uninstall re-run reports `recovery_required`; one unreadable
artifact-store manifest blocks PDF rendering; symlinked-ancestor refusals use the
protected-memory message.

**Prevention:** Any whole-file rewrite must read bytes and preserve what it did
not change. A freshness check must apply the same exclusions as the build it
guards. A status path may observe a service but never start one. A verification
classifier needs negative cases for dry-run and skip flags. Evidence that a step
"completed" must come from the step, not from the last message in history.
Model-ranked triage is advisory: the lowest-ranked candidate here reproduced.
A path that is validated against one base directory must be handed to the tool
anchored to that same base; test path-taking commands from a subdirectory as
well as the root. Text captured from stderr is not evidence of output.

## 2026-11-09: Model-Called Diagnostics Ran Without The Session Configuration

**Symptom:** A harness review through the live runtime got
`continuum_selected: false`, shell `requires_runtime_preflight` and a zero-message
context from `runtime_diagnostics`, while the session had Continuum selected and
shell blocked. A `limit: 15` request failed with `invalid_diagnostic_page` although
the tool schema only said "integer".

**Confirmed cause:** `nathan_runtime.run_tool` passes the session configuration
only to a fixed list of tools; `runtime_diagnostics` was not on it, so the model
path called it with `cfg=None`, which the module rendered as false and zero. The
slash-command path did pass the configuration, so the defect only showed through
model tool calls. The schema had no argument descriptions.

**Repair:** Add the tool to the configuration list. Without configuration, report
`configuration: unavailable`, `continuum_selected: null` and an unavailable
context, and filter retrieval as if protection were on. Describe each argument
in the docstring (limit 1 to 10) and return the permitted range with
`invalid_diagnostic_page`. The review's third finding, a privacy-safe summary of
the protected scorecard, is a separate design decision and is not part of this
repair.

**Verification:** `tests/test_runtime_diagnostics_config.py` (9 tests) fails on
the pre-fix package and passes after it; the diagnostics, Continuum and tool
tests pass (288). Release 0.20.4 tree (the commits above, without the owner's
private local adapter): non-editable install with parity, full suite 7,908
passed, 45 skipped, 0 failed, 74.97% branch coverage; Ruff, compile and the
mypy contract pass; Nathan 17 probes/31 workloads; M8 nine local passes, five
external blockers, no failures; M9 accepts. Source, history and package privacy
scans, the dependency audit, `twine check` and the isolated wheel install pass.

**Prevention:** A tool that takes the runtime configuration must be on the
injection list, and its tests must call it through `run_tool`, not only
directly. Report a missing input as unknown rather than as a default value.

## 2026-11-10: New Website Advisories Failed Hosted CI On An Unrelated Change

**Symptom:** Hosted CI on the 0.20.4 pull request failed "Website build and
safety gates" at `npm audit` although the change did not touch `website/`.

**Confirmed cause:** Advisories published since the last hosted run: `undici`
below 7.30.1 (high, through `wrangler`/`miniflare`), `glob` 14.0.1 and below and
`minimatch` below 11.0.1 (through the vendored glob adapter and
`typescript-eslint`), `satori` below 0.33.5 and `fflate` below 0.7.5 (through
`vinext`'s unused OG-image package), and `fast-uri` below 3.1.9. `main` would
fail the same gate, and the release verification runs it too.

**Repair:** `@cloudflare/vite-plugin` 1.68.0 with `wrangler` 4.157.0 (fixed
`miniflare`/`undici`); the vendored adapter moves to `glob` 14.0.4; scoped
overrides give `typescript-estree` `minimatch` 11.0.5 and `@vercel/og` `satori`
0.33.5; `fflate` is overridden to 0.7.5 and `fast-uri` updated within range. No
major-version jump of `vinext`. The adapter test's exact `glob` pin moves to
14.0.4; every behavioural adapter test is unchanged.

**Verification:** Clean `npm ci`, `npm test` (build plus 22 render, route,
dependency-security and adapter tests: 22 passed), `npm run lint` and
`npm audit` (0 vulnerabilities), locally on Node 26/npm 11. The first run failed
only the exact version pin; that failure is retained here. Hosted Node 22 CI is
still to run.

**Prevention:** An audit gate on a lockfile fails on new advisories without a
code change; expect it on any release that has been idle for weeks, and check
it before preparing the release rather than after the pull request.

## 2026-11-10: Catalog Tests Wrote Platform-Dependent Fixture Bytes

**Symptom:** Hosted Windows CI on the 0.20.4 pull request failed 11 tests in
`tests/test_algorithm_catalog_tools.py` (lengths off by one per line, `\r\n`
where `\n` was expected). Ubuntu and macOS passed.

**Confirmed cause:** Those tests were added after the last hosted run and had
only run on macOS. Owner-catalog reads are deliberately byte-lossless and
hash-bound, but the fixture helper used `Path.write_text`, which writes `\r\n`
on Windows. The product was correct; the fixture differed by platform.

**Repair:** The helper writes `text.encode("utf-8")` with `write_bytes`.

**Verification:** A pytest plugin that makes `Path.write_text` translate
newlines as Windows does reproduced exactly the same 11 failures on macOS; after
the change all 56 catalog tests pass with and without it. The file is in the M8
and Nathan source sets, so the evidence was regenerated: full suite 7,908
passed, 45 skipped, 0 failed, 74.97% branch coverage; Nathan 17/31; M8 nine
passes, five external blockers, no failures; M9 accepts. The same emulation over
the whole suite also flags a Git staging test that passes on real Windows
(Git converts line endings there), so the emulation is a reproduction aid, not a
substitute for the hosted Windows job.

**Prevention:** Fixtures for byte-exact readers must be written as bytes. Code
merged with local-only CI has not run on Windows; expect platform failures the
first time hosted CI runs again.

## 2026-11-10: A Timeout Fix Left Interrupted Shell Commands Running

**Symptom:** Automated review of the 0.20.4 pull request reported that
interrupting `ShellSession.execute()` with Ctrl-C left the command running.

**Confirmed cause:** A bug-hunt repair in this same release started the shell in
its own session so a timeout could kill the whole process group. In its own
session the shell no longer receives the terminal's SIGINT, and the new `Popen`
path cleaned up only on `TimeoutExpired`; the previous `subprocess.run` call had
killed the child on any interruption. The repair's tests covered the timeout
only.

**Repair:** On any `BaseException` while waiting, kill the process group, reap
it briefly and re-raise.

**Verification:** `tests/test_shell_session_interrupt.py` starts a shell with a
background child and interrupts the wait: before the repair the shell was still
running; after it both the shell and the child are gone and `KeyboardInterrupt`
propagates. A companion test keeps the timeout behaviour. POSIX only; the
Windows path kills the direct child as before.

**Prevention:** Moving a child process into its own session or process group
takes over responsibility for every way the wait can end, not only the timeout.
Test interruption alongside timeout whenever process-group handling changes.

## 2026-11-20: New Next.js, React And Go Advisories Failed Hosted CI On A README Change

**Symptom:** Hosted CI on a README-only pull request (#101) failed "Website
build and safety gates" at `npm audit` and "Native helper checks" at
`govulncheck`. `main` last passed both on 2026-11-10.

**Confirmed cause:** Advisories published since that run: `next` 16.0.0 through
16.4.4 (moderate; seven cache, cookie and image-optimizer advisories),
`react-server-dom-webpack` 19.2.0 through 19.2.8 (critical,
GHSA-xqc2-xf4c-x3h3) and GO-2026-6859 in `net/http` of Go 1.26.10. `main` would
fail the same gates. This repeats the 2026-11-10 website entry ten days later.

**Repair:** `next` and `eslint-config-next` 16.4.6; `react`, `react-dom` and
`react-server-dom-webpack` 19.2.9, the patched release in the 19.2 line, so no
minor-version jump. The lockfile changes only those two families. The Go
toolchain moves to 1.26.11 in `harness-gateway/go.mod`, the CI `go-version` and
the pin assertions in `tests/test_david_hardening_gate.py`. The workflow,
`go.mod` and that test are M8 sources, so the M8 report was regenerated, its
digest appended to HARD-080 and HARD-081 and the M9 audit rewritten. The Nathan
report was not regenerated; its source set is unchanged.

**Verification:** Local, macOS arm64. Website on Node 26/npm 11: clean `npm ci`,
`npm test` (22 passed), `npm run lint` and `npm audit` (0 vulnerabilities).
Gateway on Go 1.26.11: `gofmt`, `go vet`, `go test -race` and `govulncheck`
1.6.0 (no vulnerabilities). M8 keeps nine local passes, five external blockers
and no failures; the hardening gate, M9 verification and Nathan verification
pass. The first full pytest run after the Go bump failed one test,
`test_recorded_local_evidence_is_current_complete_and_honestly_blocked`, on the
stale M8 source digest; that failure is retained here. After the refresh the
suite passes (7907 passed, 48 skipped). Hosted Node 22, Linux and Windows CI
are still to run.

**Prevention:** The Go toolchain pin lives in three places (`go.mod`, the CI
workflow and the gate test) and all three are M8 sources, so a toolchain bump
needs an M8 refresh in the same change. Run `npm audit` and `govulncheck`
before opening a pull request on a tree that has been idle; an advisory
failure then shows up before hosted CI reports it.

## 2026-11-20: A Pasted Hardening Patch Did Not Pass As Its Author Claimed

**Symptom:** A patch written by another tool claimed 18 Critical and High fixes
across 21 files and that all 14 of its regression tests passed. Applied byte
for byte on PR #101's head it applied cleanly, but `ruff` failed on two unused
imports, one of the 14 tests errored, and three existing verifier-chain tests
failed. Two source-bound evidence tests also failed, as they do after any
change to their source sets.

**Confirmed cause:**

- `execution_guardrails._verifier_chain`: the new control-operator guard gained
  an `else`, which moved the `cd PATH` wrapper check into a branch where the
  prefix is always empty. `cd DIR && verifier && verifier` stopped qualifying.
- The new Boron test built a `docker inspect` fixture the broker verifier
  rejects (`tmpfs_evidence`), so its seccomp and root-alias assertions never
  ran. The "all pass" claim cannot have come from this tree.
- The test file inserted the repository root at the front of `sys.path`,
  installed a stub `ollama` module, called `os.symlink` unguarded and used a
  single-quoted inline Python command that does not qualify on the Windows
  code path. On macOS its path-policy test passed because `/var` is itself a
  symlink, not because the alias was caught.
- Review and probes found gaps the patch left open: Git configuration injected
  through `GIT_*` environment variables passed safe mode like the `git -c` form
  the patch blocks; the new flow python-node restrictions were bypassed by a
  reference that walks object internals and by generator frame attributes (the
  second returned the real `__import__`); the broker's accept-loop cap closed
  over-limit connections without the denial record a worker refusal leaves;
  redirect validation resolved DNS under the byte-accounting lock; and only the
  chunked relay counted bytes before sending.

**Repair:** The patch is committed unmodified (37326f6) and repaired in the next
commit (42fbf0c): the wrapper check restored under the guard, the test file
fixed and made portable, the `GIT_*` environment gap closed with three harmless
assignments allowed, private attributes refused in flow references and
frame/code introspection refused in python nodes, the broker refusal recorded
with slack above the session limit, a separate redirect lock, count-before-send
on the fixed-length, read-to-EOF and header paths, and a Swift test for the
integer wrap the wire fix closes. The M8 and Nathan reports were regenerated,
their digests appended to HARD-080 and HARD-081 and the M9 audit rewritten
(51bdb71). The flow module remains trusted-local; its checks are not a sandbox.

**Verification:** Local, macOS arm64, Python 3.12. The regression file was run
three ways: against the pre-patch package 16 of 17 tests fail (the seventeenth
is a positive control), against the patch as received the five tests added in
review fail, and on the repaired tree all pass. Full pytest: as received 7915
passed, 48 skipped, 6 failed; repaired 7924 passed and the two evidence tests
failed; after the evidence refresh 7926 passed, 48 skipped, 0 failed. `ruff`
and `compileall` pass. `swift test` passes (90 tests) and the release build
succeeds with two deprecation warnings for `String(cString:)`. The Ada crash
qualification (3 trials), `neon-probe` and `migration-probe` pass. The
hardening gate, M9 verification and Nathan verification pass. Hosted Linux and
Windows CI are still to run; the `xpc-probe` path, which loads a launch agent,
was not run.

**Prevention:** Treat a patch from another tool as a proposal: apply it
unmodified in its own commit, run the full suite before reading its claims as
results, and run each new regression test against the pre-patch code to prove
it fails there. A test that errors before its assertions proves nothing, and a
new test file needs a Windows and a symlink check before it reaches CI. When a
fix blocks one form of a bypass, probe the sibling forms (here the environment
form of `git -c`). Any change under `algo_cli/` or the listed tests needs the
M8 and Nathan refresh in the same pull request.

**Remaining risk:** `EffectLedger` now serializes every prepare and transition
on one cross-process lease and reads the whole store while holding it; under
sustained contention a caller gets `EffectLeaseBusy` after ten seconds. The
strict chunk-size check rejects whitespace before a chunk extension, which RFC
9112 permits. `git --exec-path`, `-C` and `--git-dir` on read-only subcommands
are still accepted by safe mode. `NeonInvocation.validate` gained a public
`executablePath:` override with no in-repo caller.

## 2026-11-20: A New wcmatch Advisory Failed The Audit, And Local Checks Had Skipped That Job

**Symptom:** Hosted CI on pull request #102 failed "Runtime quality gates" at the
locked dependency audit: `wcmatch 10.2.1`, CVE-2026-132276, fixed in 11.2. Pull
request #101 had passed the same step on the same lockfile a few hours earlier.

**Confirmed cause:** The advisory (GHSA-53pm-wgxf-c6qf: matching a crafted file
name against a pattern with several `*` takes polynomial time) was published
between the two runs. `wcmatch` is a direct runtime dependency pinned below 11,
and the fixed release requires Python 3.11 while this project supports 3.10.
The failure was first seen on GitHub because the local verification before
opening #102 ran pytest, `ruff` on `algo_cli` and `tests`, the Swift package
and the hardening scripts, but none of the quality job's own steps (`pip-audit`,
the mypy contract, the two public scans, `ruff` over `scripts`, the coverage
floor), and no packaging, wheel smoke, Rust, Go or Python 3.10 run.

**Repair:** Pin by interpreter: `wcmatch>=11.2,<12` on Python 3.11 and later,
`wcmatch>=10.2.1,<11` on Python 3.10, which has no patched release. The lock
gains `wcmatch` 11.2 and `bracex` 3.2.4 beside the 3.10 entries. The only caller
is the Irene search worker, which runs in a subprocess that is killed at its
deadline, so on 3.10 the exposure is a search that times out. `pyproject.toml`
and `uv.lock` are M8 and Nathan sources, so both reports were regenerated,
their digests appended to HARD-080 and HARD-081 and the M9 audit rewritten.

**Verification:** Local, macOS arm64. The audit step reproduced the failure
(exit 1) before the change and reports no known vulnerabilities after it. The
Irene search, path-policy and tools tests pass against `wcmatch` 11.2. The
hardening gate, M9 verification and Nathan verification pass after the refresh.
The complete local CI run for the pushed head is recorded in the pull request.

**Prevention:** Run CI locally before every push, not through GitHub Actions
(owner instruction, 2026-11-20; made a standing rule on 2026-11-21 and written
into `CLAUDE.md` and `AGENTS.md`): execute each job's own `run:` steps from the
workflow files rather than a hand-picked subset, including the quality job, the
packaging and wheel-smoke jobs, the native jobs and a Python 3.10 run. Do it in
a clean clone that holds only the refs GitHub has plus the branch under test.
In a worktree that shares its repository with other local branches, the
reachable-history scan reads those branches too and fails on work that is not
part of the pull request.

**2026-12-16 follow-up:** A separate `pip-audit --path` on the Python 3.10
installation confirmed the remaining advisory. Replace that interpreter's
unpatched matcher with bounded brace expansion, stdlib filename matching and
iterative globstar handling. Keep the patched dependency on 3.11+. Verify the
actual installed inventory, not just a requirements export: 60/60 installed
packages audited with no skips or findings. Local protected search, search
execution and path-policy pytest suites on 3.10 and 3.12 each passed 205
tests with 2 skips. The glob tests cover ordinary and recursive patterns,
negation and expansion limits, not every shell dialect or hosted OS. Keep the
upper bound first: the source-binding test rejected the reversed spelling
because it differed from the build backend's canonical requirement.

## 2026-11-24: The Test Suite Ran The Developer's Ollama CLI And Kept Opening The Ollama App

**Symptom:** During a local CI run on 2026-11-23, the Ollama desktop app on the
developer's Mac was launched six times in seventeen minutes, and its server
restarted 1,283 times, failing each time. Tests in `tests/test_yolo_mode.py`,
`tests/test_main_helpers.py` and `tests/test_repl_fixes.py` took 10 to 15
seconds each. The owner stopped the run by hand, so the two plain test jobs were
interrupted rather than failed; they passed on a rerun with the CLI blocked.

**Confirmed cause:** 59 tests in seven files ran the real `ollama` binary, 129
times per full run, all from inside the pytest process. Slash commands that
refresh runtime status (`/mode`, `/policy`, toggles, reload) reach
`model_info.fetch_model_info_from_cli`, which runs `ollama show <model>` whenever
`shutil.which("ollama")` finds one, and two stream-interruption tests reach
`theodore_runtime_services.start_local_ollama_host`, which runs `ollama serve`.
The Mac had been restarted and no Ollama server was listening. The app log
records a launch in that window each time, and each call took about five
seconds: tests that made two or three calls took 10 and 15 seconds. CI runners
have no Ollama, so hosted CI never ran the binary, and with a local server
running the calls return quickly, so earlier local runs showed nothing. The
"Testing" section of `CLAUDE.md` was right about results but not about side
effects.

**Repair:** An autouse `no_real_ollama` fixture in `tests/conftest.py`, beside
`no_native_continuum`: `shutil.which` returns `None` for `ollama` and
`ollama.exe`, and `subprocess.Popen` refuses to start a program of that name
with `FileNotFoundError`, which is what a runner without Ollama raises. Tests
that need CLI behaviour already patch in their own fakes and are unaffected.
`tests/test_oliver_ci_no_real_ollama.py` checks the guard and its narrowness,
that the doctor reports Ollama missing as on a runner, and that the model-info
lookup, the local server start and `/mode yolo` never execute an `ollama` placed
first on `PATH`; a positive control lifts the guard and sees that tripwire run.
`tests/conftest.py` is an M8 and Nathan source, so both reports were regenerated,
their digests appended to HARD-080 and HARD-081 and the M9 audit rewritten.

**Verification:** Local, macOS arm64, Python 3.12, with a recording `ollama`
tripwire first on `PATH`. Before: 7926 passed, 48 skipped in 232 s, 129 calls.
After: 7930 passed, 48 skipped, zero calls, and the suite took 206 s; the slowest
former caller now finishes in under 1.2 s. With the fixture overridden to a
no-op, the regression test fails (the doctor reports Ollama ready and the lookup
runs the tripwire). The complete local CI run for the pushed head is recorded in
the pull request.

**Prevention:** Tests must not reach the developer's own tools or services; a
new call to an external CLI or service gets a guard in `tests/conftest.py` like
these two. A test whose time is a multiple of a fixed delay is a sign of a real
external call waiting on something. When running the suite of a branch without
this guard on a developer machine, put an inert `ollama` first on `PATH`.

**Remaining risk:** The guard covers programs started from the pytest process.
A test that started a separate Python process running the CLI would not inherit
it; none did here. Tests that build a real Ollama client may still send HTTP
requests to a server at 127.0.0.1:11434 when one is running; that was not
measured and is not addressed here.

## 2026-11-28: The Chrome Pin Went Stale While The Boron Job Waited For Approval

**Symptom and cause:** Hosted CI for `main` at 661d2ee (run 45716851998)
passed every job except Boron public-browser boundary, which stopped with
`hosted_browser_security_update_stale`. That job waits for the protected
`browser-hardening` approval; it waited from 2026-11-25 to 2026-11-28. The pin
was Chrome `155.0.8059.84`. Google's newest Linux stable, `158.0.8127.88`, began
serving 2026-11-23T20:45:37Z: about 50 hours old at the merge, inside the
72-hour gate, and 120 hours old when the job ran. Running `main`'s own
`fetch_browser_release_evidence()` and `security_update_lag_ms()` locally gives
the same rejection. Nothing in PRs 101 to 103 touched the browser. This repeats
the 2026-09-22 entry.

**Repair:** Pinned `158.0.8127.88-1`: VersionHistory serving start
`2026-11-23T20:45:37.426203Z` (release-at-ms `1795466737426`) and deb SHA-256
`a656b2db00a8cb7f13a1d754f6aad91f84014906452c6dfb7f3ead93035da03b` from Google's
apt index, checked against the real download inside the build. Building the
pinned stage through `dpkg-query` on linux/amd64 measures 228 entries, digest
`b48e1fee74103088c2860f8db18ae22b507804b45d7dcd3946cf84e34ea599ab`; putting the
old Chrome version back into that lock reproduces the old digest, so Chrome is
the only changed package. Updated the image labels, SBOM purl, hosted validator,
fixtures (the newer-but-stale fixture is now `.89`, the hosted live evidence's
`browser_major` is 158) and the two docs that name the pin. Regenerated M8,
appended its HARD-080/HARD-081 rows and rewrote the M9 audit; Nathan's report
verifies unchanged.

**Verification and limits:** The local freshness check passes with zero lag. A
full linux/amd64 build of the real browser Dockerfile passes every strict
checksum, including the new lock. 802 Boron, Xenon and Carbon tests pass with 1
skip. M8 reports 9 pass, 5 blocked, 0 failures; the hardening gate, M9 and Nathan
verify. The first M8 run failed `focused_adversarial_suite` only because the
environment was an editable install (`source_shadowed`); reinstalling with
`--no-editable`, as CI does, passes. Full local CI results are in the PR. The
hosted Boron job, image publication and attestation have not run on this source.

**Prevention:** A pin passes only while it is the newest stable or the newest is
under 72 hours old, and Chrome ships about weekly. Approve the Boron deployment
soon after a merge to `main`. If it has waited more than a day, recheck
freshness locally before approving rather than approving a run that will block.
When refreshing, search for the bare major version as well as the full version
string; one fixture holds only the major.

## Repair Log Checklist

- Date and component.
- Observed symptom and confirmed cause; identify anything still unknown.
- Exact repair and its local, deployed, or operational scope.
- Verification commands, results, and evidence links.
- Prevention or regression coverage, plus remaining limits.

Never include credentials, personal state, raw sensitive logs, or unsupported
success claims. A failed check remains a failed check even after later recovery.

## 2026-11-14: Keep Native Adapter Discovery Separate From Code Execution

**Gap and cause:** Installed CLI-Anything adapters had no native agent tool
surface. A generic subprocess wrapper would incorrectly treat help/imports as
observation or bypass existing process policy. Package-manager environments can
also install successfully without exposing a command on the agent's PATH.

**Implementation:** Add bounded offline discovery plus gated adapter execution
and single-adapter installation/update. Use the same host-only bin-directory
setting for discovery, command resolution and child PATH. Native approval,
capability and protected-memory checks remain authoritative, including for help
and package changes. Require an exact harness catalog entry before installation;
never silently install an unrelated public CLI. Automatic install-on-missing is
explicit in the tool contract; existing adapters update only when requested.

**Prevention:** Preserve possible effects after partial failures, output errors,
cancellation or package changes. A process exit is not application verification.
Fixture package tests are not live installation or immutable-source qualification.
Keep the frozen source and test corpus unchanged during qualification; reject and
rerun a changed source rather than relabeling old reports. Extract public deltas
without private ancestors, modules, tests, catalogs or owner-specific delivery
records. Re-execute local CI and artifact scans on the public source before review.
No watchdog, permission, hosted-CI or publication policy is changed.

**Verification on the original November source:** The full Python suite passes 8,007
tests with 45 skips and 72.74% branch-aware coverage. Python 3.10 affected
paths pass 277 tests with 26 skips; its dependency audit covers all 47 installed
distributions with no known vulnerabilities. Ruff, 82-file mypy, compilation,
installed/source parity, Python dependency audit, website build/23 tests/lint
and npm audit pass. Go race/vet/vulnerability checks, Rust tests/format/clippy/
audit, Swift's 89 tests and release build pass. Source, wheel and sdist privacy
scans pass. A scripted console-entry fixture advertises, invokes and consumes
native discovery without executing the adapter. Nathan passes 17 checks/31
workloads; M8 passes nine local metrics and retains five external blockers;
M9 accepts the fresh producer bindings. These are local and fixture results,
not hosted-platform, real package-change or protected-process qualification.
