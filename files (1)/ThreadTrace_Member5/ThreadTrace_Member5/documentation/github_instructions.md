# Adding This Package to the Team GitHub Repository

```bash
# 1. Clone the team repo (or `git pull` if you already have it)
git clone <TEAM_REPO_URL>
cd <repo-folder>

# 2. Create your own branch
git checkout -b member5/sample-data-and-qa

# 3. Copy the package in (replace the path to where you unzipped it)
cp -r /path/to/ThreadTrace_Member5 ./ThreadTrace_Member5
#   Windows PowerShell: Copy-Item -Recurse C:\path\to\ThreadTrace_Member5 .\ThreadTrace_Member5

# 4. Check what will be committed (no .pytest_cache or __pycache__)
git status

# 5. Commit and push
git add ThreadTrace_Member5
git commit -m "Add sample data, sample PDFs, QA tests and docs (Member 5)"
git push -u origin member5/sample-data-and-qa
```
Then open a Pull Request on GitHub and ask the team leader to review it. Do not push straight to `main` unless your team agreed to.

If the repo already has a top-level `data/` or `tests/` folder, keep this package inside `ThreadTrace_Member5/` to avoid overwriting teammates' files; the team can merge folders later.
