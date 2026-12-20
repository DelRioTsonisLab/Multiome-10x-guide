# Workflows

| Workflow | What it does | When it runs |
|----------|--------------|--------------|
| `deploy-site.yml` | Builds `_site/` with `site-tools/build.sh` and deploys it to GitHub Pages | Only by hand: Actions tab, Deploy Site, Run workflow |

The repository's Pages source must be set to **GitHub Actions** (Settings, Pages)
for the deploy job to succeed.
