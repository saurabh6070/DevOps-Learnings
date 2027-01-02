# 🧠 Git Internals

## 1. 🧠 Git Internals (Advanced)

### 1.1 📁 The `.git` Folder Structure

When you run `git init`, Git creates a `.git/` directory:

```
.git/
├── HEAD            → Points to the current branch (e.g., refs/heads/main)
├── config          → Local repository configuration
├── objects/        → All Git objects (commits, trees, blobs)
│   ├── pack/       → Packed objects for efficiency
│   └── info/
├── refs/
│   ├── heads/      → Branch pointers (refs/heads/main, etc.)
│   └── tags/       → Tag pointers
├── hooks/          → Git hook scripts
├── index           → The staging area (binary file)
└── COMMIT_EDITMSG  → Last commit message
```

### 1.2 🔑 Git Objects & SHA-1 Hashing

Every object in Git (commit, tree, blob) is stored by its **SHA-1 hash** — a 40-character hex string derived from the content. This ensures integrity: the same content always produces the same hash.

```bash
# Compute the SHA-1 hash Git would assign to a file:
git hash-object <file-name>

# Write an object to the database:
git hash-object -w <file-name>
```

### 1.3 👉 The HEAD Pointer

`HEAD` is a special file in `.git/HEAD` that points to the **current branch reference**.

```bash
cat .git/HEAD
# Output: ref: refs/heads/main

# In detached HEAD state (points directly to a commit):
# Output: a1b2c3d4e5f6...
```

### 1.4 🔗 Refs (References)

Refs are human-readable names pointing to specific commits.

```bash
# View all refs:
git show-ref

# Branch refs:
cat .git/refs/heads/main       # SHA of the latest commit on main

# Tag refs:
cat .git/refs/tags/v1.0
```

---

## 2. 🔬 Git Cat-File

`git cat-file` is a low-level command for inspecting objects in Git's internal database.

### Git's Internal Object Model

```
📦 Commit
    └── 📂 Tree  (directory snapshot)
          ├── 📄 Blob  (file content)
          ├── 📄 Blob  (file content)
          └── 📂 Tree  (subdirectory)
                └── 📄 Blob  (file content)
```

| Object | Description |
|--------|-------------|
| 📦 **Commit** | Root node; points to a tree and stores metadata (author, message, parent) |
| 📂 **Tree** | Represents a directory; contains pointers to blobs and other trees |
| 📄 **Blob** | Leaf node; stores the actual raw file content |

### 2.1 Commands

```bash
git cat-file -t <object-hash>    # Show object type (commit/tree/blob)
git cat-file -p <object-hash>    # Show object content
git cat-file -s <object-hash>    # Show object size in bytes
```

### 2.2 Example Workflow

```bash
git log --oneline                    # Get a commit hash
git cat-file -p <commit-hash>        # → tree hash, parent, author, message
git cat-file -p <tree-hash>          # → list of blobs and sub-trees
git cat-file -p <blob-hash>          # → raw file content
```

---
