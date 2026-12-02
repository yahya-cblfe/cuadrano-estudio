Task: PUBLISH CUADRANO ESTUDIO (Yahya approved publishing, 2026-12-02)
Folder: ~/Documents/ai-jobs/cuadrano-estudio. The site in ./site is built (STATUS.md "Status: finished").
1. Final QA: no secrets/.env/tokens/large raw renders in the repo (add .gitignore; keep repo < 500 MB, use compressed media). Check no prospect business names or logos appear.
2. Create a PUBLIC GitHub repo yahya-cblfe/cuadrano-estudio with `gh repo create` (gh is logged in), commit and push (normal push, never force).
3. Publish with GitHub Pages (from ./site via a GitHub Actions Pages workflow, or a gh-pages branch). Add a CNAME file with `estudio.cuadrano.com` and set the Pages custom domain to estudio.cuadrano.com via `gh api`. Enforce HTTPS once the cert is issued.
4. Do NOT touch DNS (Grok Bot adds the Cloudflare DNS record). Report the github.io URL and the exact DNS record needed in STATUS.md, then a final line "Status: published".
Rules: never force-push, never read .env/credentials/tokens, no emails.
