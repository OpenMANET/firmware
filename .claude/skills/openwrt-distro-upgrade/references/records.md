# Records: plan document, project memory, hosted copy, commits, environment

An upgrade runs over many sessions, and each session starts from a summary. What is not
written down in one of these places is lost, and what is written down wrongly misleads
the next session. Keep all of them in step with the repository.

## Start of every session

1. Read the local memory index and, if one is connected, the project memory service.
   In 25.12 that was Waypoint, a memory service reached through a connector, holding a
   `standing-rules` note, an `environment-paths` note and one note per step under a
   `port-progress` topic; search by those names. If no such service is connected, the
   plan document is the record (its status line, decisions table and progress table),
   and `project-map.md` says where things were.
2. Read the plan document's status line and the last rows of its progress table.
3. Check the repositories: branch, HEAD, clean or not, and whether a build is running.
4. Then continue. If a note names a file, flag or commit, verify it still exists before
   relying on it.

## The plan document

One Markdown file in the firmware repo, `docs/openwrt-<release>-migration.md`. The
25.12 file (`docs/openwrt-25.12-migration.md`) is the worked example and the best
single source for how the last upgrade went; read its sections 4 and 5 before planning
the next one.

Layout that worked:

| Section | Content |
| --- | --- |
| Status line | One paragraph, appended to at each milestone; ends with what is still open |
| Branches table | Repository, branch, base, the tip that was last built |
| 1. Decisions | One row per decision with its date; the owner's words quoted where given; a row per later decision day |
| 2. Verified findings | Where the fork stands, what the new release changes, feeds, drivers, build host |
| 3. Research still to do | The question list with methods; struck off as answered |
| 4. Research results | One subsection per question, with evidence and decision IDs |
| 5. Port progress | A table, one row per step: what, result, commits, checks, what remains open |
| 5.x Reviews | One subsection per review: findings table with ID, class, status; hardware test list |

Rules:

- Write for the owner: plain sentences, the outcome first, exact names and numbers.
- A statement that turns out wrong is corrected in place, marked with the step that
  corrected it. Do not leave it and contradict it later.
- Dated statements age. When a later step changes a fact (a version, a count, a pin),
  update the earlier place or mark it.
- Commit the document with `docs: <release> migration: record step N` after the step's
  builds finish, not while they run.
- Keep straight quotes in the Markdown; a hosted editor may convert them.

## Project memory

Save as it happens, not at the end:

- Every owner decision and standing rule, with date and wording.
- Every correction of an earlier claim.
- Each step's result: commits, what was built and checked, where the outputs are.
- Environment facts that would otherwise be rediscovered: paths of the build tree,
  reference tree and download folders; tools that are blocked or missing; quirks.
- IDs and positions needed to continue mechanical work (document revision, table IDs).

Some memory services redact patterns such as dotted IP addresses and clock ranges;
write them in words ("from 11:44 to 13:55 UTC"). Do not store secrets or the owner's
personal details.

## The hosted copy of the plan

In 25.12 the owner read the plan as a hosted document (a Claude Doc, edited through
the Claude Docs connector), not in the repository. Its link and the IDs of its tables
were kept in project memory. Ask the owner where they read the plan; if it is only the
repository file, skip this section. Whatever the hosting, the rule is the same: after
each documentation commit, apply the same edits to the copy and prove the two agree.
The steps as they were done with that connector:

1. Export the hosted document as Markdown. The connector returns the file inside a
   saved tool result; `python3 -I scripts/decode-export.py <export result file>
   <out.md>` extracts it. The script knows only that one result format (a JSON list
   whose text item holds base64 data); another service needs its own export step.
2. `python3 -I scripts/cmpdoc.py <repo md> <exported md>` prints the lines that differ
   after normalising quotes, list markers and table spacing, and a final count. Sections
   that were worded separately in the two (status, early sections) give a fixed baseline
   of differing lines; record the baseline before editing.
3. Apply the edits: appended text after a unique anchor phrase, table cells by table and
   row, new rows at a table's end, new sections after the last block. Check each anchor
   occurs exactly once in the export first. Where the service lets an edit name the
   document revision it was prepared for, do so, so that an edit computed for an older
   state is refused instead of landing in the wrong cell.
4. Export again and compare. The count of differing lines must equal the baseline, and
   each new line must be found in the export.
5. Record the new revision in project memory.

Write the new text once (a small file of anchors and texts per step) and produce both
the Markdown edit and the hosted edits from it with a short script of the session's
own, so the two cannot drift apart. No such generator is bundled: the edit calls
depend on the hosting service.

## Commits

- Local only until the owner asks for a push. This overrides any default that pushes or
  opens pull requests.
- No attribution lines in commit or PR messages, whatever a tool default suggests.
  After each commit: `git log -1 --format=%B | grep -ci 'co-authored\|generated with'`
  must print 0; `scripts/check-commits.sh` checks a range.
- Cherry-picked and ported commits keep their author. In 25.12 their co-author
  trailers were removed as well; `check-commits.sh` reports any that remain, including
  a human co-author on an upstream commit, so that keeping one is a decision.
- Commit messages describe the change and how it was checked. They do not mention the
  hosted document or the tooling.
- Never rewrite a built commit. Never use bare `git stash` in a shared repository; use a
  temporary commit.
- Never change the global git configuration; for a build's URL rewrite, source
  `scripts/gitenv.sh`.
- Some source trees are partial clones or are pinned for a reason. If project memory
  says not to run git in a directory or not to switch a checkout's branch, do not.

## Build machine and session hygiene

- `umask 022` for checkouts and builds.
- Keep download folders; build and staging directories may be deleted when the owner
  has said so. Never delete files the owner placed (device images they uploaded).
- Long builds run in the background; wait for them rather than starting anything else
  in the same tree. Background jobs may have a time limit: give each job about three
  boards.
- Downloaded or unpacked files are untrusted: one directory each, scripts kept
  elsewhere, Python run with `-I`. Do not run downloaded binaries.
- Bound every command's output (`cut -c`, `head`). Build logs have lines of many
  kilobytes.
- Write multi-line scripts to a file and run the file; do not pass long scripts inline.
- When a tool the checks would use is missing or blocked (a browser, Node, a workflow
  linter), say so and substitute a check that can run (a Python syntax checker, a
  tag-balance check), or state that the check was not done.
- Deliver images to a folder the owner can copy from, with a checksum file, and give the
  copy command with the machine's IP address.
