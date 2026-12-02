# SpecTree — the two levels, the digest, the manifest and the check that keeps them honest

*Created: 2026-10-08*

## Abstract — read this first

**The one-line version.** Every agentic topic is written twice: a general
*pattern* in the shared mounts, and a short *fill-in* in the project's own
mounts. A one-line-per-rule *digest* is loaded in full every session, a
*manifest* lists every mount and spec file, and a script fails when any of
them drift apart. When a shared pattern moves, the owner says `update agent`
and the project's own level is brought back in line with it. Every owner
command is listed by `pixi run agentic --help`.

**What this document is.** The rule for how a conforming project lays out
its agentic documents: the two levels, the digest, the manifest, and the
check. It names no project and no tool-specific path beyond the mount
layout every conforming project shares.

**Why it exists.** Agentic documents grow by accretion. The same rule
ends up written in three files, a general rule sits in a project file where
no other project can reuse it, and a rule that is correctly stated but two
links away loses to a fresh instruction sitting one token from where it
needs to win. One project met all three, and a session broke a rule that
was written down. The two levels remove the copies. The digest puts the
rules in view. The check stops the drift from coming back.

**What you will find.** §1 the mount layout. §2 the two-level rule and the
`Fills in` line. §3 the digest. §4 the manifest. §5 the check. §6 what a
project's own files state. §7 `update agent`: bringing the project's level
up to date when a shared pattern has moved. §8 the owner commands, and
`pixi run agentic --help` that lists them.

**Who it is for.** Whoever sets up a conforming project's agentic
documents, and whoever adds a rule to them.

**What you need to do with it.** When you write a rule, ask which level it
is. If another project could use it unchanged, it goes in a shared mount.
If it names a command, a path or a choice, it goes in the project's
fill-in. Then add its line to the digest in the same change.

```mermaid
graph TD
    subgraph SHARED["shared, read-only: .agent/.distant/"]
        P1["dev-sync: DevSpecs, AgentConduct,<br/>Versioning, SpecTree"]
        P2["ticket: TICKETLIFECYCLE"]
        P3["documentation: DOCSTYLE, DocSpecs"]
    end
    subgraph LOCAL["the project's own: .agent/.local/"]
        F1["session entry: CLAUDE.md<br/>(the map, the digest pointer)"]
        F2["spec mount: AdditionalSpecs, AGENT,<br/>digest, AgenticManifest"]
        F3["work mount: checklist, versioning,<br/>DevTickets/"]
    end
    P1 -->|"Fills in:"| F2
    P1 -->|"Fills in:"| F3
    P2 -->|"Fills in:"| F3
    P3 -->|"Fills in:"| F2
    F1 -->|"load in full"| F2
    CHECK["the spec-tree check"] -.->|"links, fills-in lines,<br/>digest, manifest"| LOCAL
    UPD["update agent (§7)"] -.->|"pull what moved,<br/>re-derive the local level"| LOCAL
    HELP["pixi run agentic --help (§8)"] -.->|"lists the owner commands"| F1

    classDef here fill:#1565C0,color:#fff,stroke:#111,stroke-width:2px;
    class CHECK here;
```

---

## 1. The mount layout

`.agent/` is a plain directory. It is never itself a repository. Every
repository inside it is declared directly in the project's developer spec,
each answering only to its own flags. The path says who may edit:

| Under | Is | Edited by |
|---|---|---|
| `.agent/.distant/` | shared: the same for every conforming project, on its `main` branch | nobody in the project. A change goes to the shared repository and reaches every project that mounts it |
| `.agent/.local/` | the project's own, on a branch named after the project | the project |

A shared repository holds one topic that a project can mount alone: the
development philosophy, the ticket lifecycle, the documentation
conventions. A local repository answers one question: what an agent is
handed at session start, how the product is built, how work gets done.

## 2. The two-level rule

Every agentic topic has **one pattern and at most one fill-in**.

- **The pattern** (shared) states the rule, why it exists, and the choices
  it leaves open. It names no project, no path inside a project and no
  command of a specific tool.
- **The fill-in** (local) opens with a line directly under its
  `*Created:*` line:

  ```markdown
  *Fills in: ../../.distant/dev-sync/Versioning.md*
  ```

  and states **only**: the choice the project made and why; the project's
  own names (commands, paths, files, branches); and any exception, with the
  owner's name and a date. It never restates the pattern. When the pattern
  needs a change, the change goes in the pattern.

A project with no choice to make and no exception needs no fill-in. That is
the strict necessary.

A local document that is the product's own specification (its
architecture, its audit findings) has no pattern above it. It is marked
`standalone` in the manifest instead of carrying a `Fills in` line.

## 3. The digest

`digest.md`, in the project's spec mount, holds **every MUST and NEVER of
the spec tree, one line each, with a citation** to the file and section it
comes from. Nothing else: no rationale, no abstract, no example. The
project's session entry file tells every agent to load it in full at the
start of every session.

It exists because of the failure in the abstract. The full documents stay
behind the ordinary lazy, pointer-based reading, and the digest is the floor
under forgetting one of their rules.

A digest line never replaces its source. When a line and its source
disagree, the source wins and the line is fixed in the same change that
noticed.

## 4. The manifest

`AgenticManifest.md`, in the same mount, is the one list of:

- every agentic mount (path, repository, side, role), and
- every spec file in them, with how the digest treats it (`cited`, or
  `exempt: <reason>` for a file that states no rule of its own), and, for
  a local file, whether it fills in a pattern or is `standalone`.

Whoever adds or removes a mount, or adds a spec file, changes the manifest
in the same change.

## 5. The check

A script in the project (run on its own and as part of its test suite)
checks the following. A broken link whose source lives in a shared mount is
reported and never a failure, because the project cannot fix another
repository's prose.

1. **Links.** Every Markdown link in a declared spec resolves.
2. **Reachability.** Every declared spec is reachable from the session
   entry file by some chain of links.
3. **Manifest.** The mounts in the manifest are the mounts the developer
   spec declares, no more and no fewer, and every file it lists exists.
4. **Digest.** Every citation in the digest resolves, and every declared
   spec is cited by at least one line, or exempt with a reason. The script
   cannot check that a line still says what its source says. That stays
   editorial upkeep.
5. **Fills in.** Every `*Fills in:*` line names a file that exists on the
   shared side, and every local spec in the manifest either carries one or
   is `standalone`.
6. **Owner commands.** `pixi run agentic --help` lists the commands of §8,
   and every command it lists has its orders in the session entry, and the
   reverse.

A check that is not run drifts, and drift is how the copies came back the
first time. Running it is part of finishing a change.

## 6. What a project's own files state

| File | States |
|---|---|
| Session entry (`CLAUDE.md`) | what the project is, an instruction to load the digest, the reading order, a pointer to the checklist, and the orders of every owner command a pattern defines (`implement`, AgentConduct §4.1; `update agent`, §7; `transfer ticket`, AgentConduct §4.4; `write DevPlanTicket` and `plan`, TICKETLIFECYCLE §9) with the project's own tools named. A map, not a manual |
| `AgenticManifest.md` | the mounts and spec files (§4) |
| `digest.md` | the rules, one line each (§3) |
| each fill-in | its choices, names and exceptions (§2) |

It does not state what a shared document already states.

## 7. `update agent` — when a shared pattern has moved

**The trigger.** The owner says `update agent`. It is an owner command, like
`implement` (AgentConduct §4.1): the request itself is the permission, and
the project's session entry states it as orders, naming its own tools,
because an agent follows what it loads every session and not a rule two
links away. The typical moment is a tree status showing a shared mount
behind its remote: another project changed a pattern, and this project's
fill-ins, digest and orders were written against the old one.

**What it does, in this order.**

1. **Find what moved.** Ask the project's tree tool which shared mounts
   (`.agent/.distant/`, read-only) are behind their remote, and say which.
   None behind, and the last run's check clean: say so, and stop.
2. **Bring them up.** Fast-forward only those mounts to their remote, with
   the project's tree tool. Never edit a shared mount, never merge into it,
   never push it. A mount that cannot fast-forward (it holds local edits or
   commits) is reported and left as it is: the owner decides.
3. **Read what changed.** For each mount that moved, the diff between the
   old and the new commit, file by file. That diff, and only that, is the
   work: a pattern that did not move needs nothing.
4. **Re-derive the project's level.** For every changed pattern, follow the
   spec tree down to the local files it reaches:
   - each fill-in whose `*Fills in:*` line names it: a choice the new
     pattern leaves open, a name it now asks the project to state, a rule
     the fill-in restated and must now drop;
   - every digest line citing it: reworded, added or removed, so the digest
     again holds every MUST and NEVER (§3);
   - the session entry's orders for owner commands (§6): a new order, or a
     changed one, written with the project's own tools named;
   - the manifest: a spec file added to or removed from a shared mount
     (§4).
5. **Ask, never invent.** A choice the new pattern leaves to the project is
   asked of the owner before it is written, as the open decisions of a
   ticket are (AgentConduct §4.1 step 2). A recommendation is never the
   answer.
6. **Check.** Run the spec-tree check (§5) and the project's own gates. A
   local document that now contradicts a pattern is a failure, not a note.
7. **Report and hand over.** For each mount: the commits it moved by, in one
   line each. For each local file: what changed and which pattern change
   caused it. The decisions asked and their answers. Then one commit
   message for the project's local repositories (AgentConduct §2). The
   shared mounts have nothing to commit: they only moved forward.

**What it never does.** It never edits a shared mount: a pattern found
wrong is reported, and the change goes to the shared repository, never into
a local copy of it. It never changes the product's code: a pattern that asks
for a code change becomes a ticket. It never releases: re-deriving the
agentic level changes no command of the product, so it needs no version
(Versioning §3), unless the owner asks for one. It never commits or pushes
unless the owner asks (AgentConduct §1).

**The first time.** A project whose session entry does not state the
`update agent` orders yet cannot obey them. The first run is the owner
saying `update agent (SpecTree §7)`: the agent reads this section, and the
first local change it makes is writing these orders into the session entry,
with the project's tools named.

## 8. The owner commands, and where to find them

**Every conforming project answers `pixi run agentic --help`.** It prints
the owner commands an agent obeys in this project, one per line: the
command as the owner types it, what it does in a few words, and the section
that defines it. It lists at least:

| Command | Does | Defined in |
|---|---|---|
| `implement <ticket>` | a worker implements the ticket, an orchestrator quotes it and makes the release call | AgentConduct §4.1 |
| `update agent` | pulls the shared mounts that moved and re-derives the project level from them | §7 |
| `transfer ticket` | carries the tickets of `DevTickets/dependencies/` to the Operating Spaces they name | AgentConduct §4.4 |
| `write DevPlanTicket <object>` | writes a plan cut into lanes for parallel workers, and archives the object it came from | TICKETLIFECYCLE §9.1 |
| `plan <goal>` | writes the roadmap of a goal for people holding ORX and DEV1, DEV2, … | TICKETLIFECYCLE §9.2 |

A project adds its own commands below them, never instead of them.

**Why.** The orders of each command live in the session entry (§6), where
an agent reads them; the owner, who types the commands, needs the list
without opening that file. One task that prints it is the same in every
project, so the owner never has to remember which project knows which
command.

**What it is not.** It prints; it runs nothing. The commands are said to
the agent in the session, and the orders in the session entry are what
binds it. The list and the orders must agree: a command in one and not the
other is a failure of the check (§5), and is fixed in the same change.
