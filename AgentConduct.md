# AgentConduct — finishing a change: the checklist shape, the commit message, and credit

*Created: 2026-09-21*

## Abstract — read this first

**What this document is.** Three rules every project that declares
conformity to **DevSpecs** follows when a change is finished: the *shape*
a before-committing checklist takes, how a commit message is written, and
how AI-assisted work is credited. None of it names a command, a file, or a
module — those belong in the consuming project's own `CLAUDE.md` (or
equivalent), which fills this shape in with its own specifics.

**Why it exists.** `CLAUDE.md` in a conforming project used to restate
these three rules in full, project by project, in nearly identical words
each time. That is drift waiting to happen: a wording fixed in one
project's `CLAUDE.md` does not reach the others, and a reader cannot tell
which parts of a checklist are this project's own judgement and which are
the same rule every project follows. Stating it once here and pointing to
it is the fix.

**What you will find.** §1 the before-committing checklist, as a shape a
project fills in. §2 the commit-message rule, in full — this one has no
project-specific half. §3 attribution: crediting AI assistance without
co-signing it. §4 the pair rule: implementing a ticket takes a worker and
an independent orchestrator, and why that split is the same one §1.3
already draws for a version bump; §4.1 what a project must state, as
orders, for the rule to bind, §4.2 how to gate it, and §4.3 how several
workers implement one ticket in parallel, under one orchestrator, §4.4
the boundary of an Operating Space: an agent never writes into another one,
and `transfer ticket` is the one exception, and §4.5 the integrity guard: a
worker's working copy never enters a commit, checked by
`scripts/tree_integrity.py`.

**Who it is for.** Anyone — human or agent — finishing a change in a
project that declares conformity to DevSpecs. A project's own `CLAUDE.md`
is who tells you the concrete commands; this file is why the shape looks
the way it does.

**What you need to do with it.** Read your project's own before-committing
checklist first — it is the one with the actual commands. Come here when
it points here, or when you are drafting a commit message and want the
rule in full.

```mermaid
graph TD
    CLAUDE["a project's own CLAUDE.md<br/>concrete commands"] -->|"shape defined here"| AC["AgentConduct.md<br/>YOU ARE HERE"]
    AC --> CL["§1 checklist shape"]
    AC --> CM["§2 commit-message rule"]
    AC --> AT["§3 attribution"]
    AC --> PR["§4 pair rule<br/>§4.1 trigger and orders · §4.2 gate<br/>§4.3 parallel workers · §4.4 one Operating Space,<br/>transfer ticket · §4.5 no working copy in a commit"]
    PR -->|"§4.5, gated by"| TI["scripts/tree_integrity.py<br/>pre-commit hook · --rev in CI"]
    STYLE["DOCSTYLE.md"] -->|"the finishing-report bar,<br/>the same discipline applied to prose"| AC

    classDef here fill:#1565C0,color:#fff,stroke:#111,stroke-width:2px;
    class AC here;
```

---

## 1. Before committing — the shape

A project's own checklist fills in concrete commands under headings in
this order. [DevSpecs.md](DevSpecs.md)'s `Testing` section already states
the first two in prose; this restates them as checklist shape and adds the
two that follow from a project taking versioning and multi-repository
commits seriously.

1. **Lint and the full test suite pass.** Before any merge to the project's
   main branch, and before any task is considered closed — not only before
   a merge.
2. **If the project dogfoods its own tool** — manages its own working
   state through a tool it also ships, the way a build system might check
   its own configuration — that tool's own status or health command must
   report no errors, run from the tree's own root. A green test suite
   proves the code works in isolation; it does not prove the tool can
   still describe a real, tracked instance of itself. See `Testing`,
   above, for the general statement of why a green suite is necessary but
   not sufficient.
3. **A version bump, where the project's release discipline calls for
   one at this point, is a judgement call.** It is made by a reader who
   can tell "a flag was renamed" from "a flag was added" — something no
   diff states on its own — never something CI performs automatically on
   a push or merge. CI verifies a bump was made correctly; it does not
   decide that one is due, and it is never given the credentials to write
   one. A project may still choose to track a separate, mechanical build
   or change counter that *does* advance automatically with every change;
   the judgement call is specifically about what the release itself
   promises, not about every counter a project keeps.
4. **Deliver one commit message (§2), and use it unchanged in every
   repository the change touched**, as text in the report that closes the
   work — the project's own repository and each mounted configuration
   repository that changed. They commit separately, but they carry the
   same message: not one message per repository, and not a variant
   worded for each. A reader who was away from the work should be able to
   read it and know what landed, without opening the diff.

**Whether to commit, and whether to push, are the owner's call, made
separately, every time.** Deliver the message and stop; committing and
pushing are not implied by a finished checklist. This holds even when
nothing on the hosting platform's own branch protection would stop an
agent running under the owner's own credentials from pushing anyway — a
ruleset that exempts the account these commands run as is not a rule that
happens to also cover this case, it is *no* barrier at all, which is
exactly why the barrier has to be this one instead. Approval to push once
does not carry to the next command, the next task, or the next session.

## 2. The commit-message rule

**Starts with `<project-name>-<version>`. One message. Plain English.
Three lines at most.**

- **Starts with `<project-name>-<version>`.** The project's own name,
  one dash, then its packaging manifest's current version, no space and no
  `v` (`widget-3.1.0`, never `widget3.1.0`, `widget 3.1.0` or `widget
  v3.1.0`). The dash is for the reader: a name that ends in a digit stays
  readable (`lib2-1.0.0`), and a project that tags its releases the same
  way reads alike in `git log` and `git tag`. Bump the version (§1.3)
  before writing the message, so the version it reads is current. This is
  what lets a reader scanning `git log` tell which release a change
  shipped in without cross-referencing anything else.
- **One message.** Write the *same* message for every repository the
  change touched — a project repository and the configuration repository
  that goes with it are two halves of one story, not two stories. Do not
  write a variant per repository.
- **Plain English.** Say what the change does for the person using the
  project, in words they would use. This is a deliberate tightening of
  [DOCSTYLE.md](../documentation/DOCSTYLE.md) §5, which exempts commit messages generally —
  here they are not exempt. The reader is somebody scanning `git log`
  months later, not somebody holding the diff.
- **No quote character.** The message holds no apostrophe (`'`), no
  double quote (`"`), no backtick and no `$`. The owner commits it from a
  shell, where each of them ends or opens a quoted string and breaks the
  command. Write `the version of the file`, not `the file's version`;
  `do not`, not `don't`; no quoted words. An agent proposing a message
  checks it for these characters before it delivers it.
- **Three lines at most.** The whole message, not three paragraphs and not
  a subject line plus three. No bullet lists, no file inventories, no
  ticket numbers: the diff already says which files moved, and an archived
  planning ticket already says why.

This governs the messages a person or an agent writes by hand. It says
nothing about messages a project's own tooling generates for itself, such
as an automated formatting or housekeeping commit.

## 3. Attribution

**An agent is not credited on commits.** No co-authorship trailer and no
"generated with" line on any commit, merge, or pull request, in any
repository of a project's tree.

Work done by an LLM agent under contract is a paid service, not
authorship. Publishing and the scientific world already draw this line:
paid assistance is acknowledged, not co-signed. Co-authorship is the right
word for work given freely; it is the wrong word for work invoiced.

### Two rules, because naming an agent serves two different purposes

Credit and accountability are not the same thing, and they do not belong
in the same place. One is published; the other is nobody's business but
the people doing the work.

**The publication rule — public, and one place only.** The agent is named
in the project's own `README.md`, in a section stating which tools were
used, and in no other public place. That section is the whole of the
credit, so it carries the honesty commit trailers would otherwise have
carried. It names the tools used on the project; it does not name who did
which piece of work, because credit at that granularity is exactly the
co-signature the rule above refuses.

**The accounting rule — private, and never published.** What each agent
actually did belongs in the project's own private record of its work:
which task was served, which agent and role acted, its vendor and model
version, the states the work moved between, and how far the project's own
specs were followed. That is a record of work performed under contract,
not a by-line — the same distinction that makes paid assistance
acknowledged rather than co-signed, applied to the other half of the
question. It stays private for the reason a project's whole planning
surface is private (see [DevSpecs.md](DevSpecs.md)'s `Planning` section):
how the work is decided and
who did which part is internal, while the product is public. **A record
of what an agent did must never reach a public repository**, and nothing
in it may be copied into one.

Neither rule licenses the other. Naming an agent in the private accounting
record is not permission to name it on a commit, and the public credit is
not a summary of the accounting.

A project's own `AdditionalSpecs.md` or planning surface says where its
own accounting record lives and what fields it carries; this file states
only that the two rules are separate and neither substitutes for the
other.

## 4. The pair rule — worker and orchestrator

**Implementing a ticket takes at least two agents.** One implements; a
second, independent one quotes the work and writes the record of what
happened. The worker never scores itself.

| Role | Does |
|---|---|
| **Worker** | Implements the ticket |
| **Orchestrator** | Quotes the work against the project's own conformity criteria, writes the record, and makes the release judgement calls that follow from it — see §1.3 |

**Why the same role does both.** §1.3 already puts the version-bump
judgement — MAJOR vs. MINOR vs. PATCH — in the hands of "a reader who can
tell a renamed flag from a new one." That is a conformity judgement, the
same kind this rule asks the orchestrator to make about the ticket as a
whole. Splitting the two across different agents would ask one to judge
the diff and a different one to judge what the diff did to the public
contract, with no reason for the two verdicts to agree.

**What "independent" must mean, minimally.** The orchestrator is not the
process that did the work. It reads the diff, the ticket, and the checks,
and forms its own view — it does not accept the worker's account of what
happened as fact. That account is a claim; testing it is the whole job.

**What this is not.** Not a third-party audit. The orchestrator is another
agent, commissioned by the same person, often from the same provider and
the same model family as the worker. The split removes the *direct*
conflict of interest — an agent scoring its own work — which is the one
that would make a conformity score worthless. It does not remove
correlated blind spots between two instances of a similar model, and a
project should not claim more independence than that.

**Scope.** The rule governs *implementing* a ticket. Drafting, ranking,
and closing tickets is orchestration work already, and does not call for a
second orchestrator to quote the first. A project stating this rule in its
own `CLAUDE.md` should say so explicitly, or it reads as requiring two
agents to file a one-line short ticket.

### 4.1 Stating the rule so it binds

A project that adopts the pair rule **must** state the following in the
file its agents load at the start of every session, **as orders**, not as a
description of what implementing involves:

1. **The trigger.** The owner asking to implement a ticket is the explicit
   request to launch the orchestrator, with the tool the project's coding
   harness provides for launching another agent. It needs no further
   permission. The project names that tool; this pattern does not, because
   tools differ between harnesses and change their names.
2. **The owner's decisions come first.** Every open decision a ticket
   leaves to the owner is asked before the first edit. A recommendation is
   never the answer.
3. **What the worker never does.** It never makes the release-version
   judgement (§1.3), never writes the record, and never scores its own
   work.
4. **The loop.** The orchestrator quotes; the worker fixes every defect;
   the same orchestrator quotes again, until nothing blocking is left.
5. **The end.** Only then is the ticket closed and the commit message (§2)
   delivered.
6. **The lanes.** When a ticket splits its work into lanes (§4.3), the
   session the owner talks to launches one worker per lane, in parallel,
   each isolated in its own working copy, and one orchestrator for the
   whole ticket. It never merges a lane the orchestrator has not passed.
   It removes each lane's working copy once the lane is merged, and
   delivers no commit message while `scripts/tree_integrity.py` refuses
   the tree (§4.5).
7. **One Operating Space.** Nobody, neither the lead nor a worker nor the
   orchestrator, writes outside the Operating Space it was launched in
   (§4.4). Work another Operating Space must do becomes a ticket in the
   `dependencies/` folder of this one, and nothing else. A launch prompt
   repeats this to every worker and to the orchestrator. Only the owner
   command `transfer ticket` carries such a ticket over, never an
   `implement` run.

**Why orders.** A coding harness usually carries its own instruction, given
as an order, not to launch other agents unless the user explicitly asks. A
rule written as a description ("implementing a ticket takes two agents")
does not visibly contradict that order, so the order wins and the agent
works alone. Stating that the owner's request *is* the explicit request
removes the conflict instead of hoping it is resolved the right way. A
rule that was written, cited and read every session was still broken;
rewriting it as orders is the fix.

### 4.2 Gating it

A project whose tooling allows it **should** refuse to close a ticket that
has no orchestrator's record, at the moment the work is handed over: a
commit, a merge, or a check run before either. A rule that costs nothing
to break at that moment gets broken even when it is read.

Such a gate **cannot prove** that the two agents were really separate: one
agent can write a record that names two roles. It turns "forgot" into
"refused" and nothing more. A project must not claim more for it (see
*What this is not*, above).

### 4.3 Several workers in parallel

**One ticket may be implemented by several workers at once, under one
orchestrator.** It is worth it when the work splits into lanes that touch
different files, and it is the default for a ticket that names its lanes.
It is never worth it when two lanes would edit the same file: they then wait
for each other anyway, and the merge undoes the time saved.

| Role | Holds | Never |
|---|---|---|
| **Lead**, the session the owner talks to | Asks the owner's decisions (§4.1 step 2); launches the workers and the orchestrator; hands each worker its lane and the frozen interfaces; relays every defect to the worker that owns it; merges a lane once the orchestrator passes it, then removes that lane's working copy and branch (§4.5) | Writes a lane's code while that lane has a worker; scores; releases; records |
| **Worker**, one per lane | Implements its lane, in its own isolated working copy (a branch or a worktree), on the files the lane owns; codes against a frozen interface with a stub when the lane it depends on is not merged yet | Touches another lane's files, the version files, the CHANGELOG's version heading, or the ticket; releases; records; scores |
| **Orchestrator**, one for the ticket | Freezes the interfaces the lanes share, before any lane starts; quotes each lane on its own, then the merged whole at each gate; writes one record per lane; makes the release call (§1.3) once, for the merged whole; archives | Implements; is any of the workers |

**The order.**

1. **Freeze first.** The interfaces two lanes share (a data format, a record
   type, a function's signature) are written in the project's spec by the
   orchestrator before any worker starts. A lane that needs no shared
   interface may start at once.
2. **Run the lanes.** The lead launches every ready worker in one go, so
   they run at the same time. A lane waiting for another's code does not
   wait: it uses the frozen interface and a stub, swapped at the merge.
3. **Quote each lane.** The orchestrator quotes a lane as soon as it is
   done; its defects go back to that lane's worker; the same orchestrator
   quotes again (§4.1 step 4), lane by lane.
4. **Gate the whole.** When the lanes of a wave are passed, the lead merges
   them and the orchestrator quotes the merged result: the checks run once
   on it, the files several lanes add to are reconciled, and the release
   call is made for the whole (§1.3), never per lane. Each merged lane's
   working copy is removed before that quote, and the orchestrator runs
   the integrity guard (§4.5) as one of the checks.
5. **Close.** As §4.1 step 5, once, for the ticket, and only when the
   integrity guard finds the tree clean.

**Why one orchestrator, not one per lane.** The release call and the
record are about what the ticket did to the project, and only the merged
whole shows that. Several orchestrators would each judge a part and none
the result: the same split §4 refuses between the record and the version.

**Why isolation.** Two workers in one working copy see each other's
half-done edits, and a failing check cannot be traced to a lane. Each lane
in its own copy keeps every check and every quote about one lane.

**What a project states.** Its own session file names the harness tool and
option that launch a worker in its own working copy, and says that the lead
launches the ready lanes at once (§4.1 step 6). A ticket that wants lanes
lists them with the files each owns, the interfaces to freeze, and the
waves; the owner command `write DevPlanTicket` writes every plan that way
(TICKETLIFECYCLE §9.1). These lanes are temporary workers of one run; they are not the
roadmap of TICKETLIFECYCLE §8, which coordinates people across several
tickets and is a different document.

### 4.4 One Operating Space, never two

**An agent writes only inside the Operating Space (OSp) it was launched
in.** A ticket implemented in OSp1 may need a change that belongs to OSp2: a
script, a spec, a ticket of OSp2. The agent does not make it, and does not
write a ticket into the `DevTickets/` of OSp2 either: OSp2 has its own
owner, its own ranks and its own roadmap, and a ticket that appears there
unannounced breaks all three. Reading OSp2 to understand the need is
allowed; writing is not.

**What the agent does instead.** It writes a short ticket for OSp2 in its
own tree, `DevTickets/dependencies/<OSp2-name>/<name>.md`
(TICKETLIFECYCLE §1.2), names it in its report, and, when its own ticket
cannot finish without the answer, marks that ticket as waiting for it. The
ticket stays there until the owner says `transfer ticket`.

**The orchestrator checks it.** A diff that touches a path outside the
Operating Space is a blocking defect, whatever its content.

**Why.** A worker that writes into a neighbour Operating Space is right
about the need and wrong about the place: the neighbour cannot see who
asked, why, or what it blocks, and two Operating Spaces change at once with
no decision taken on either side. Keeping the request where it was made
leaves the record there, and lets the owner decide when it crosses.

#### `transfer ticket` — the one exception

**The trigger.** The owner says `transfer ticket`, optionally naming a
ticket or a target Operating Space. It is an owner command, like
`implement` (§4.1): the request is the permission, and the project's
session entry states it as orders, with its own tools named. It is the only
time an agent writes in another Operating Space, and it is never part of an
`implement` run: no worker, lead or orchestrator transfers a ticket.

**What it does, in this order.**

1. **List what waits.** Every file under `DevTickets/dependencies/`, or the
   ones the owner named. None: say so and stop.
2. **Find each target.** The subfolder names the receiving Operating Space.
   Its path, and where its own `DevTickets/` sits (TICKETLIFECYCLE §1.1),
   are read from that Operating Space, never guessed from the folder name.
   A target that cannot be found for certain is asked of the owner.
3. **Copy, and only that.** Each ticket is copied, unchanged, to the
   `DevTickets/shortTickets/<name>.md` of its target. A file of that name
   already there stops the transfer of that ticket and is asked of the
   owner. Nothing else is written on the receiving side: no plan, no rank,
   no spec, no roadmap, no commit. The receiving side turns it into plans
   on its own owner's word (TICKETLIFECYCLE §6.1).
4. **Close it on the sending side.** The original gets one last line saying
   where it went and on which date, then moves to
   `DevTickets/archive/.closedUserTicket/<YYYYMMDD>_<name>.md`
   (TICKETLIFECYCLE §6). An empty `dependencies/<OSp2-name>/` is removed.
5. **Report.** Each ticket, where it came from and where it went; the
   questions asked and their answers; one commit message (§2), used
   unchanged in the repositories of both sides, starting with the name and
   version of the sending project. No version bump, no commit, no push
   unless the owner asks: moving a ticket changes no command of either
   product.

### 4.5 No working copy in a commit — the integrity guard

**A worker's working copy never enters a commit.** Parallel workers (§4.3)
each get their own copy of the repository. Some coding harnesses create it
*inside* the project's own working tree (Claude Code's `isolation:
"worktree"` writes it to `.claude/worktrees/agent-<id>`). Such a copy is a
repository of its own: a commit tool that stages everything (`git add
--all`) does not copy its files, it records a **gitlink**, a bare pointer to
the commit the copy is on. That commit is usually a lane's local work that
was never pushed, so the branch tip then names an object no clone can
fetch, under a path every tool reads as a nested repository.

**This happened** (ComplexGitSync, `HT-BETA`, 2026-12-03): two releases
made with lanes carried seven such gitlinks, six of them to commits that
existed on no remote. The status check reported no error, the orchestrator
did not see them, and the owner had to remove them by hand. Every rule of
§4.3 had been followed; none said where the copies were or that they had
to go.

**The rule, for every project that runs lanes.**

1. **Ignore the harness's working-copy folder** in the project's
   `.gitignore` (for Claude Code: `.claude/worktrees/`), in the change that
   first runs lanes.
2. **Remove each lane's working copy once it is merged**, and its branch:
   `git worktree remove <path>`, then delete the branch. The lead does it
   (§4.3), before the orchestrator quotes the merged whole.
3. **Run the guard before delivering a commit message.** The lead and the
   orchestrator run `scripts/tree_integrity.py` from the root of every
   repository the change touched. It refuses a gitlink that `.gitmodules`
   does not declare, an untracked repository inside the tree that `git add
   --all` would turn into one, and a worktree left inside the tree. A
   refusal is a blocking defect: no commit message is delivered while it
   stands.
4. **Install it as a hook.** `python3
   .agent/.distant/dev-sync/scripts/tree_integrity.py --install-hook` writes
   a `pre-commit` hook into the repository, so `git commit`, and every tool
   that calls it, refuses the tree on its own. Hooks are not cloned: a
   project's install or bootstrap instructions say to run it once per
   clone. It never overwrites an existing hook; it prints the line to add.
5. **Audit the tip in CI**, where a project has CI: `tree_integrity.py --rev
   HEAD` checks a commit's tree alone and fails on the same gitlinks, so a
   tip that slipped past a hook (`--no-verify`, a clone without the hook) is
   still caught before it spreads.

**Why a script, and not only a rule.** §4.2 already says it: a rule that
costs nothing to break at the moment the work is handed over gets broken
even when it is read. A gitlink is invisible in a diff summary and in a
status line; only a check that looks for it finds it. The script lives in
this shared repository so that every project that mounts it runs the same
check, and a fix to it reaches all of them.

**What a project states.** Its own session file names the harness's
working-copy folder, says where the guard runs (the hook, its pre-commit
checks, its CI), and adds it to the checks its orchestrator runs. A project
that runs no lanes still installs the hook: a stray repository can enter a
tree in other ways, such as a clone made in the wrong folder.
