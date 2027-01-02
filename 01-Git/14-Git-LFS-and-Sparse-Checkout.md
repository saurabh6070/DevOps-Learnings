# 📦 Git LFS, Partial Clone, and Sparse Checkout

Some repositories are too big to download in full: they hold large binaries, or many projects in one place. This note shows how to clone, merge, and work in them while downloading only what you need.

### 🔹 Key takeaways

- Git LFS keeps small pointer files in Git and stores the large files elsewhere.
- `GIT_LFS_SKIP_SMUDGE=1` before a Git command leaves the pointers in place and downloads no large files.
- `git lfs pull --include="path"` downloads only the large files you need, later.
- Sparse checkout limits which directories appear in your working tree. Partial clone limits what Git downloads.

## 📌 1. Which Tool Solves Which Problem?

| Your problem | Tool | What it skips |
|---|---|---|
| Large binaries stored in LFS make clone and merge slow | Skip LFS smudge | LFS file content |
| The repository has many directories and you need only one | Sparse checkout | Files in the working tree |
| The repository has a huge history of file versions | Partial clone (`--filter=blob:none`) | File content, until it is needed |
| A CI job needs only the latest commit | Shallow clone (`--depth 1`) | Older commits |

They can be combined, as section 7 shows.

## 📌 2. What is Git LFS?

Git stores every version of every file. Text compresses well, but ten versions of a 500 MB video can add about 5 GB to every clone.

**Git LFS (Large File Storage)** is an extension that commits a small text file, called a **pointer**, in place of the large file. The real content goes to an LFS server, such as the one GitHub provides.

A pointer looks like this (example values):

```text
version https://git-lfs.github.com/spec/v1
oid sha256:4d7a214614ab2935c943f9e0ff69d22eadbb8f32b1258daaa5e2ca24d17e2393
size 524288000
```

Think of a coat-check ticket: Git carries the ticket, and LFS hands over the coat when you ask. The comparison stops at ownership: anyone with access to the repository can use the same ticket, as often as they like.

Two filters do the swapping:

| Filter | Runs when | What it does |
|---|---|---|
| **clean** | `git add` | Large file → pointer |
| **smudge** | Files are written to disk: `clone`, `switch`, `merge`, `pull` | Pointer → large file, downloading it if needed |

"Skipping LFS" means skipping the **smudge** step.

### 🔹 Install and track files

```bash
# macOS
brew install git-lfs

# Debian/Ubuntu
sudo apt update && sudo apt install git-lfs

# Once per user account: registers the filters in your global Git config
git lfs install
```

```bash
git lfs track "*.mp4"                 # Writes a rule to .gitattributes
git add .gitattributes demo.mp4
git commit -m "Add demo video with LFS"
git push                              # Uploads the LFS content, then the commits
```

Keep the quotes around `"*.mp4"`. Without them the shell expands the pattern and only today's files are tracked.

```bash
git lfs ls-files                      # Lists the files stored in LFS
```

> ⚠️ `git lfs track` does not change large files that are already in the history. `git lfs migrate import` does, but it rewrites history, so agree on it with your team first.

> 💰 Hosting providers limit LFS storage and bandwidth, and may charge beyond the free quota. Repeated CI clones can use it up, which is one more reason to skip downloads.

## 📌 3. Skip LFS While Cloning

![Animated flow: git clone with GIT_LFS_SKIP_SMUDGE downloads commits and pointers from the Git server, leaves pointers on disk, then git lfs pull fetches the chosen large files from the LFS server](images/06-lfs-skip-clone-flow.gif)

*Cloning without LFS content, then downloading what you need*

1. `git clone` asks the Git server for the repository.
2. The server sends commits and small files, including the LFS pointers.
3. Smudge is skipped, so the pointers are written to disk as they are.
4. Later, `git lfs pull` asks the LFS server for the files you chose.
5. The LFS server sends them, and they replace their pointers.

### 🔹 For one clone

```bash
# Linux, macOS, Git Bash
GIT_LFS_SKIP_SMUDGE=1 git clone <repo-url>
```

```powershell
# Windows PowerShell: the variable stays set until you remove it
$env:GIT_LFS_SKIP_SMUDGE = "1"
git clone <repo-url>
Remove-Item Env:GIT_LFS_SKIP_SMUDGE
```

### 🔹 Verify that the content was skipped

```bash
cd <repo-name>
git lfs ls-files
```

Example output:

```text
4d7a214614 - demo.mp4
9f2c1b77aa * logo.psd
```

`-` means only the pointer is on disk. `*` means the full file is there.

### 🔹 Download what you need later

```bash
git lfs pull --include="videos/demo.mp4"      # One file
git lfs pull --include="videos/,*.psd"        # A directory and a file type
git lfs pull --exclude="datasets/"            # Everything except one directory
git lfs pull                                  # Everything for the current commit
```

`git lfs pull` is `git lfs fetch` (download to `.git/lfs`) followed by `git lfs checkout` (replace pointers on disk).

## 📌 4. Skip LFS While Merging

A merge writes changed files to disk, so smudge runs again and can download every large file the other branch changed. The variable from section 3 covered only that one clone command, so set it again:

```bash
git switch main
git fetch origin
GIT_LFS_SKIP_SMUDGE=1 git merge origin/feature/new-videos
```

`git fetch` itself does not download LFS content. The merge result is complete and safe to commit, because Git only ever stores the pointers.

![Animated flow: git merge combines the pointers from both branches, skip smudge writes the pointer to disk, and the merge commit is created without contacting the LFS server](images/06-lfs-skip-merge-flow.gif)

*Merging without LFS content*

1. The merge reads the pointer files from both branches.
2. Git creates the merged result, which also contains pointers.
3. Smudge is skipped, so the working tree receives pointers.
4. The merge commit is recorded. The LFS server was never contacted.

The same prefix works for every command that writes files:

```bash
GIT_LFS_SKIP_SMUDGE=1 git pull
GIT_LFS_SKIP_SMUDGE=1 git switch feature/new-videos
GIT_LFS_SKIP_SMUDGE=1 git rebase origin/main
GIT_LFS_SKIP_SMUDGE=1 git cherry-pick <commit-hash>
```

### 🔹 When an LFS file conflicts

If both branches changed the same large file, Git reports a conflict in the **pointer**. Don't combine the two pointers by hand: each describes one complete file. Choose a side:

```bash
# Keep the version from your current branch
GIT_LFS_SKIP_SMUDGE=1 git checkout --ours -- videos/demo.mp4

# OR keep the version from the branch being merged
GIT_LFS_SKIP_SMUDGE=1 git checkout --theirs -- videos/demo.mp4

git add videos/demo.mp4
git merge --continue
```

> ⚠️ During a **rebase** the meanings swap: `--ours` is the branch you are rebasing onto, and `--theirs` is your own commit.

To look at both versions before choosing, download them and write each to a separate file:

```bash
git lfs fetch origin main feature/new-videos
git lfs checkout --to ours.mp4   --ours   videos/demo.mp4
git lfs checkout --to theirs.mp4 --theirs videos/demo.mp4
# Compare them, choose a side as above, then:
rm ours.mp4 theirs.mp4
```

Use the names of the two branches you are merging in the `fetch` command.

To cancel the whole merge instead:

```bash
GIT_LFS_SKIP_SMUDGE=1 git merge --abort
```

## 📌 5. Skip LFS for Everything

Typing the prefix each time is easy to forget. Choose how widely to skip:

| Scope | Command | Undo |
|---|---|---|
| One command | `GIT_LFS_SKIP_SMUDGE=1 git ...` | Nothing to undo |
| This terminal | `export GIT_LFS_SKIP_SMUDGE=1` | `unset GIT_LFS_SKIP_SMUDGE` |
| This repository | `git lfs install --local --skip-smudge --force` | `git lfs install --local --force` |
| All your repositories | `git lfs install --skip-smudge --force` | `git lfs install --force` |
| Some paths in this repository | `git config lfs.fetchexclude "datasets/,*.mp4"` | `git config --unset lfs.fetchexclude` |

`--force` replaces filter settings that already exist. Undoing a setting does not download anything by itself; run `git lfs pull` afterwards.

`lfs.fetchexclude` also applies to `git lfs pull`. To download an excluded file once, clear the exclusion for that command:

```bash
git lfs pull --include="datasets/sample.csv" --exclude=""
```

Check what is active:

```bash
git config --show-origin --get-regexp '^(filter\.lfs|lfs)\.'
echo "$GIT_LFS_SKIP_SMUDGE"
```

With skip-smudge on, the filter lines contain `--skip`.

> ⚠️ After skipping, a program that opens the file reads a three-line text file. Errors such as "invalid image" or "not a zip file" in a build usually mean that `git lfs pull` is missing.

## 📌 6. Sparse Checkout: Only the Directories You Need

A **monorepo** keeps many projects in one repository. If you only work on `backend/`, the other directories waste disk space and slow down your editor and `git status`.

**Sparse checkout** tells Git which directories to write to your working tree. The others still exist in every commit; they are just not on your disk.

![Directory diagram: a shop repository where README.md and backend are on disk, while frontend, infra and docs are in Git but not written to disk](images/06-sparse-checkout-tree.png)

*After `git sparse-checkout set backend`*

### 🔹 Start with a new clone

```bash
git clone --filter=blob:none --sparse <repo-url> shop
cd shop
ls                                    # Only files from the top level
git sparse-checkout set backend       # Choose your directory
ls
```

Output for a repository with `backend`, `docs`, `frontend` and `infra`:

```text
README.md
backend
```

- `--sparse` starts with only the files at the top level.
- `--filter=blob:none` is a **partial clone**: Git downloads all commits and directory listings, but fetches file content only when it is needed.

> 💡 `--sparse` alone hides files but still downloads them all. Add `--filter=blob:none` to save download time as well. The server must support it; GitHub and GitLab do.

### 🔹 Use it in an existing clone

```bash
git sparse-checkout set frontend docs
```

Tracked files elsewhere disappear from disk, and nothing is deleted from the repository. Commit or stash your work first: Git keeps files with uncommitted changes and prints a warning.

### 🔹 Everyday commands

| Command | What it does |
|---|---|
| `git sparse-checkout set backend docs` | **Replaces** the list with these directories |
| `git sparse-checkout add infra/terraform` | **Adds** to the list |
| `git sparse-checkout list` | Shows the list |
| `git sparse-checkout reapply` | Applies the list again, for example after a merge |
| `git sparse-checkout disable` | Brings every file back |

Files at the top level are always present. Choosing `infra/terraform` also brings the files directly inside `infra/`, but not its other subdirectories. This is **cone mode**, the default since Git 2.37. On Git 2.25 to 2.36, run `git sparse-checkout init --cone` first.

### 🔹 Verify

```bash
git status
git ls-files -t                       # H = on disk, S = skipped
```

`git status` reports the state, for example:

```text
You are in a sparse checkout with 50% of tracked files present.
```

### 🔹 Merging in a sparse checkout

Merges, pulls and commits include **all** directories, even hidden ones. If a hidden file conflicts, Git writes it to disk so you can resolve it:

```text
CONFLICT (content): Merge conflict in docs/guide.md
```

Resolve and commit as usual, then run `git sparse-checkout reapply` to hide the file again.

## 📌 7. Combine Them

For a large monorepo that also uses LFS:

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --filter=blob:none --sparse <repo-url> shop
cd shop
GIT_LFS_SKIP_SMUDGE=1 git sparse-checkout set backend
git lfs pull --include="backend/"     # Only if backend needs its large files
```

`sparse-checkout set` writes files to disk, so it needs the prefix too.

In CI, where history is rarely needed, add `--depth 1`:

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --filter=blob:none --sparse <repo-url> shop
```

> ⚠️ Don't use a partial or shallow clone as a backup: it is incomplete. For a full copy, use `git clone --mirror <repo-url>` and then `git lfs fetch --all` inside it.

## 📌 8. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| A large file is a few lines of text | Smudge was skipped, or LFS is not installed | `git lfs install`, then `git lfs pull` |
| `git lfs pull` still leaves pointers | `lfs.fetchexclude` or `lfs.fetchinclude` is set | Check `git config --get-regexp '^lfs'`, then pass `--include` and `--exclude=""` |
| `git: 'lfs' is not a git command` | The extension is missing | Install `git-lfs` |
| Clone fails with an LFS quota or download error | The LFS server refused the download | Clone with `GIT_LFS_SKIP_SMUDGE=1`; you can still work on the code |
| `paths ... outside of your sparse-checkout definition` on `git add` | The file is in a hidden directory | `git sparse-checkout add <dir>`, then add the file again |
| A hidden directory came back after a merge | Git needed it to show a conflict | Finish the merge, then `git sparse-checkout reapply` |
| A command pauses or fails when offline | A partial clone is fetching missing content | Reconnect, or make a full clone before travelling |

## 📌 9. Practice

Create a small monorepo and a "server" copy on your machine. No account is needed.

```bash
cd "$(mktemp -d)"
git init -b main seed && cd seed
git config user.name "Student"
git config user.email "student@example.com"
mkdir -p frontend backend infra/terraform docs
echo "# shop" > README.md
echo "ui"     > frontend/app.js
echo "api"    > backend/main.py
echo "tf"     > infra/terraform/main.tf
echo "guide"  > docs/guide.md
git add . && git commit -m "Initial monorepo"
cd ..
git clone --bare seed shop.git
git -C shop.git config uploadpack.allowFilter true    # Lets this server do partial clones
```

1. Clone `shop.git` so that only `backend` and the top-level files are on disk.
2. Add `infra/terraform` without losing `backend`.
3. Prove that `docs/guide.md` is still in the commit although it is not on disk.
4. Bring everything back.
5. You must merge a branch that changes 20 GB of LFS videos, and you only want to check the code. Which commands do you run, and how do you get one video afterwards?

<details>
<summary>Solutions</summary>

```bash
# 1. file:// makes Git use its normal transfer; a plain path ignores --filter
git clone --filter=blob:none --sparse "file://$PWD/shop.git" shop
cd shop
git sparse-checkout set backend
ls

# 2. add keeps the existing list; set would replace it
git sparse-checkout add infra/terraform
git sparse-checkout list

# 3. The commit lists the file, and Git fetches its content on demand
git ls-tree -r --name-only HEAD
git show HEAD:docs/guide.md

# 4.
git sparse-checkout disable
ls
```

```bash
# 5. The merge needs only the pointers
git fetch origin
GIT_LFS_SKIP_SMUDGE=1 git merge origin/<branch>
git lfs pull --include="videos/demo.mp4"
```

</details>

## 📌 10. Interview Questions

**Q1. You cloned with `GIT_LFS_SKIP_SMUDGE=1`, but a later merge downloaded gigabytes. Why?**

The variable applied only to the clone command. The merge wrote files to disk, so smudge ran again. Use the prefix on the merge, or set it for the repository with `git lfs install --local --skip-smudge --force`.

**Q2. Is it safe to commit and push a merge made while skipping LFS?**

Yes. Git stores pointers whether or not the real files are on disk. The content is already on that remote's LFS server. Pushing to a *different* remote is another matter: its LFS server may lack the content, so run `git lfs fetch --all` first.

**Q3. What is the difference between sparse checkout and partial clone?**

Sparse checkout controls which files are on disk. Partial clone controls which objects are downloaded. Sparse checkout alone still downloads everything, so large monorepos use both.

**Q4. Does sparse checkout restrict who can read a directory?**

No. Anyone who can clone the repository can read all of it. To restrict access, use separate repositories.

## 📌 11. Official References

- [git-lfs-install](https://github.com/git-lfs/git-lfs/blob/main/docs/man/git-lfs-install.adoc), [git-lfs-pull](https://github.com/git-lfs/git-lfs/blob/main/docs/man/git-lfs-pull.adoc), [git-lfs-checkout](https://github.com/git-lfs/git-lfs/blob/main/docs/man/git-lfs-checkout.adoc) and [git-lfs-config](https://github.com/git-lfs/git-lfs/blob/main/docs/man/git-lfs-config.adoc)
- [git-sparse-checkout](https://git-scm.com/docs/git-sparse-checkout)
- [git-clone](https://git-scm.com/docs/git-clone) for `--filter`, `--sparse` and `--depth`
