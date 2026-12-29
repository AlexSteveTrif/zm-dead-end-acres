---
name: wrap-up
description: Ends a working session on the Sunnyvale map so the next one can carry on without losing anything. Writes down what was done and what's next, commits, pushes and hands over. Use when I type /wrap-up, or say yes to starting a new session.
argument-hint: [anything the next session should know]
---

# Wrap up this session

What I want to pass on, if I typed anything: $ARGUMENTS

1. **Stop at a clean point.** Wait for a build or copy that's running. Finish what's half done, or write down exactly where it stands.

2. **Look things up instead of remembering them.** Run `git status`, `git log origin/main..HEAD --oneline` and `sync.ps1 builds`. Read back through my messages for anything I asked for that isn't done.

3. **Write it down.**
   - `docs/STATUS.md`: bring all of it up to date. What's in my game, what's made but not in it yet, what nobody has tried in the game, which of my notes are open, and what comes next. Under 60 lines.
   - `CHANGELOG.md`: is everything players would notice in the entry for its version?
   - `docs/LOG.md`: a new entry at the top, in the shape of the others.
   - `docs/LESSONS.md`: a line for anything that broke or surprised us. Take out what turned out to be wrong.
   - `docs/PLAN.md`: tick what's done, and add any of my notes that aren't in it.
   - Scripts in the temporary folder that would be missed: move them into `tools/`. The next session can't see that folder.

4. **Commit and push.** One commit for each finished objective, not for each change, in my name only. If there are several unpushed commits for the same objective, fold them into one first. Run `git fetch` first. If a version went into my game, run `sync.ps1 release` after the push. Leave files that aren't ours alone, such as `AGENTS.md`.

5. **Hand over.** If I asked for a new session, start it in this same folder and not in a worktree, because `game-path.txt` and the reference images aren't in Git. Give it a short brief: what to do first, and anything from this conversation that isn't in the files. If you can't start one, tell me to open a new session in this folder and type "carry on".

6. **Tell me** in a few lines what got done, what to try in the game, and where the new session is. Then stop working in this one, so two sessions never change the same files.
