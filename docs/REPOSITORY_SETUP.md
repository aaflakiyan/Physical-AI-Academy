# Create the new GitHub repository and publish the Academy

This source package is independent of CausalForge. **The new repository has not been created automatically.**

## GitHub website (once)

1. Open https://github.com/new and set owner to `aaflakiyan`.
2. Enter the repository name **Physical-AI-Academy** and description **Learn Physical AI by building reproducible simulated robots.**
3. Choose **Public** (if you want open-source teaching materials), tick **Add a README file** so GitHub creates a working `main` branch, and leave the licence and `.gitignore` selectors empty because those files are included here.
4. Click **Create repository**.

## Let ChatGPT publish it, or publish yourself

**Simplest:** Once you have created the repository with a README, send its URL in the chat. The connected GitHub integration can create a commit containing the Academy files and update that existing repository's branch; it cannot create repositories.

**Manual alternative:** Clone the initial repository, then copy the *contents* of the extracted `Physical-AI-Academy` folder (including `.github`, `.devcontainer`, `.gitignore`) into the clone, replacing the initial README.

```bash
git clone https://github.com/aaflakiyan/Physical-AI-Academy.git
cd Physical-AI-Academy
# Copy the extracted source files into this cloned directory first.
git add .
git commit -m "Initial Physical AI Academy: MuJoCo Lab 01"
git push origin main
```

GitHub will require authentication via your configured SSH key, Git Credential Manager, or GitHub CLI. **Do not paste personal access tokens into scripts or into chat.**

## Review and protect

Check Actions → **Physical AI Academy Lab 01**. After tests pass, add branch protection if desired. To host public web lessons later, add a static GitHub Pages frontend separate from this single-user FastAPI/MuJoCo API. Do not publish the API on the internet without isolation and authentication.
