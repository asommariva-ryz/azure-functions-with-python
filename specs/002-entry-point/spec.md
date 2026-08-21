# Feature Specification: Python Entry Point & Programming Model Chapter

**Feature Branch**: `REQ-02-entry-point`

**Created**: 2026-08-21

**Status**: Draft

**Input**: User description: "Tutorial chapter: Python entry point & programming model — `function_app.py`, decorators, routing, how the host loads the app."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reader requests every documented route and gets the documented response (Priority: P1)

A reader who completed chapter 01 starts the local Functions host exactly as
the new chapter instructs and sends an HTTP request to each route the chapter
documents. Every request returns precisely the response the chapter says it
will, so the reader experiences routing as observable, repeatable behavior
rather than an abstract idea.

**Why this priority**: The workspace constitution requires working software over
prose; a chapter about routing that cannot be demonstrated live teaches nothing.
This story is the chapter's proof of correctness.

**Independent Test**: Start the local host using only committed files and the
chapter's instructions, issue one HTTP request per documented route, and compare
each response against the response documented in the chapter.

**Acceptance Scenarios**:

1. **Given** a clean checkout of this branch with prerequisites installed,
   **When** the reader follows the chapter's run instructions, **Then** the
   local host starts without errors and serves every route the chapter
   documents.
2. **Given** the running host, **When** the reader sends the documented HTTP
   request for each documented route, **Then** every response matches the
   documented status and body.

---

### User Story 2 - Reader understands the entry point file line by line (Priority: P2)

The reader opens the tutorial chapter and reads a plain-language walkthrough of
the application's entry point file: what the file is, why the host treats it as
the starting place, what the app object represents, what a decorator is and
what the route decorator declares, and how a function handler turns an incoming
HTTP request into a response. Every non-obvious term is defined at first use in
language suitable for someone who has never written Python or used Azure.

**Why this priority**: The audience is brand new to both technologies;
understanding this file is the foundation for every later chapter (settings,
testing, REST APIs, triggers).

**Independent Test**: Read the chapter top-to-bottom as a Python-and-Azure
novice; confirm every concept it uses is explained before or at first use, and
that the explained anatomy matches the actual committed entry-point file.

**Acceptance Scenarios**:

1. **Given** the chapter document, **When** a reader with no prior Python or
   Azure experience reads it sequentially, **Then** no concept is used before
   it is explained in plain language.
2. **Given** the committed entry-point file, **When** the reader compares it
   against the chapter's walkthrough, **Then** every element of the file is
   accounted for by the explanation, and nothing is explained that does not
   exist in the file.

---

### User Story 3 - Reader sees how the host discovers and loads the app (Priority: P3)

The reader learns — at a conceptual level appropriate to a beginner — what
happens between running the start command and the first successful HTTP
response: how the local host finds the entry point file, loads the declared
functions, and maps incoming URLs to handlers. The explanation is grounded in
something the reader can observe themselves (the host's startup output naming
the loaded functions), not in internals they cannot see.

**Why this priority**: "How the host loads the app" demystifies the framework
and prepares readers for later chapters that add functions and configuration;
it ranks below running and reading the code because it is comprehension support
rather than a standalone deliverable.

**Independent Test**: Follow the chapter's observation exercise: start the host
and confirm the startup output lists each function the chapter says will be
listed, matching the routes documented.

**Acceptance Scenarios**:

1. **Given** the running local host, **When** the reader inspects the startup
   output as the chapter directs, **Then** every function the chapter claims is
   loaded appears there, under the name/route the chapter documents.
2. **Given** the chapter's conceptual explanation of host loading, **When** the
   reader requests an undocumented URL path, **Then** the observed behavior
   (no matching function) is consistent with what the chapter predicted.

---

### User Story 4 - Reader verifies their understanding with a self-check (Priority: P4)

The chapter ends with at least one short self-check exercise in which the
reader predicts, before requesting it, which handler will answer a given URL
and what the response will be — then confirms by actually making the request.
An answer key follows so readers can check themselves without leaving the
chapter.

**Why this priority**: Active recall converts reading into understanding for a
beginner audience; it is cheap to include but is reinforcement rather than core
content.

**Independent Test**: Complete the self-check exercise using only the chapter:
the prediction can be made from the chapter alone, and the answer key matches
observed behavior of the running app.

**Acceptance Scenarios**:

1. **Given** only the chapter, **When** the reader attempts the self-check
   prediction, **Then** all information needed to predict correctly is present
   in the chapter.
2. **Given** the answer key, **When** the reader performs the confirming
   request against the running host, **Then** the observed response matches the
   answer key exactly.

### Edge Cases

- What happens when the reader requests a URL path no decorator declares? The
  chapter documents the observed "no matching function" behavior so readers are
  not surprised.
- What happens when the host starts while another process already holds the
  port? The chapter points back to the chapter-01 fix rather than re-explaining
  it.
- What happens when two functions declare the same route? The chapter states
  (at beginner level) that overlapping routes make the mapping ambiguous and
  must be avoided, consistent with what the host enforces.
- What happens when the entry-point file contains a mistake (e.g., a malformed
  declaration)? The chapter notes that the host fails to load the affected
  function and shows where the error surfaces, so readers can self-diagnose.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A tutorial chapter document MUST exist covering the entry point
  file, decorators, routing, and how the host loads the application, written
  for readers with no prior Python or Azure experience.
- **FR-002**: The chapter MUST document only behavior that demonstrably runs on
  this branch; every code excerpt shown MUST match the committed code exactly.
- **FR-003**: Every HTTP route documented in the chapter MUST be served by the
  local host and return exactly the documented response when requested as
  documented.
- **FR-004**: Where the entry-point file is extended beyond its chapter-01
  state to demonstrate a concept, each addition MUST be minimal and MUST serve
  a stated teaching purpose recorded in the chapter.
- **FR-005**: The chapter MUST explain, at beginner-conceptual level, how the
  local host discovers the entry point file and maps incoming URLs to
  handlers, grounded in output the reader can observe from the running host.
- **FR-006**: The chapter MUST explain what a decorator is and what the route
  declaration controls (which URL reaches which handler), in plain language.
- **FR-007**: Every non-obvious technical term used in the chapter MUST be
  defined in plain language at or before its first use.
- **FR-008**: If any documented route differs from the README's current run/
  smoke-check instructions, the README MUST be updated in the same change so
  repository documentation stays accurate.
- **FR-009**: All changed code MUST pass the project's configured lint/format
  checks.
- **FR-010**: The chapter MUST include at least one self-check exercise with an
  answer key whose predictions are verifiable against the running app.

### Key Entities *(include if feature involves data)*

- **Function App (local)**: the unit the host loads; at this stage contains the
  chapter-01 HTTP-triggered function plus, at most, minimal teaching additions
  permitted by FR-004.
- **HTTP-triggered function**: a named handler that receives a request and
  returns a response; the unit the URL-to-handler mapping resolves to.
- **Route**: the URL path (and any parameter placeholders) that selects which
  handler answers a request; the chapter's central concept.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Starting from the chapter's instructions alone, a reader reaches
  a running host and receives correct responses from every documented route
  within 15 minutes.
- **SC-002**: 100% of code excerpts in the chapter match the committed code
  byte-for-byte (verified by diffing during development).
- **SC-003**: During development, every documented route was exercised with an
  actual HTTP request that returned the documented response (verification log
  exists in the feature's tasks/notes).
- **SC-004**: Lint and format checks pass on the full changed codebase.
- **SC-005**: The self-check exercise is solvable from the chapter alone and
  its answer key matches observed app behavior exactly.

## Assumptions

- Audience: complete beginners to both Python and Azure; every non-obvious
  concept is explained in plain language (user decision).
- Deliverable is one chapter document (`docs/02-entry-point.md`) plus, if
  needed to make concepts demonstrable, minimal changes confined to the
  existing entry-point module (e.g., a second route or query-parameter
  variation). No new dependencies, frameworks, or abstractions (constitution V).
- Existing state carried over from REQ-01: one HTTP-triggered template
  function in the v2 programming model (entry-point module + decorators),
  host configuration, committed sample settings, README, and chapter 01.
- The v2 programming model produced by the scaffolding tool in REQ-01 is
  canonical; the chapter documents that model, not alternative models.
- Verification gate: the local host serves all documented routes; each
  documented route returns its documented response when requested; lint/format
  gates pass (user decision).
- Out of scope for this requirement: configuration & settings (later
  requirement), automated tests & debugging workflows (later requirement),
  REST API design patterns (later requirement), non-HTTP triggers/bindings
  (later requirement), deployment to Azure (later requirement).
- Chapter language is English; shell examples target macOS/Linux-style shells
  consistent with chapter 01.

## Clarifications

### Session 2026-08-21

- Q: May the entry-point module be modified to demonstrate concepts, or must it stay exactly as chapter 01 left it? → A: Minimal modifications are allowed only where they aid teaching (e.g., a second route or query-param variation); keep changes minimal and purposeful. (Determinable from requirement description.)
- Q: How deep should the "how the host loads the app" explanation go? → A: Conceptual level only, grounded in observable host startup output; no dive into tool/source internals. (Assumption — recommended option.)
- Q: Should non-HTTP triggers or bindings be covered in this chapter? → A: No; triggers & bindings are a separate later requirement. (Determinable from roadmap.)
- Q: Must the README be touched if code changes alter documented routes? → A: Yes, minimally — only to keep run/smoke-check instructions accurate. (Assumption — recommended option.)
- Q: What is the completion verification gate for this chapter? → A: Host serves all documented routes; curl of each documented route returns the documented response; lint/format checks pass. (Determinable from requirement description.)
