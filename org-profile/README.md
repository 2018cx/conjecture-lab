# LBD Organization Profile Kit (`.github` repo)

On GitHub, creating a public repository named **`.github`** inside your organization (e.g. `lbd/.github` or `lbd-research/.github`) containing `profile/README.md` automatically renders that file as your organization's public homepage.

## 3-Step Setup

1. **Create the organization on GitHub** (GitHub does not expose an API for creating public orgs):  
   Visit <https://github.com/organizations/plan>, pick **Free**, and create `lbd` (if taken, try `lbd-research`, `lbd-science`, `lbd-bio`, or `lbd-discovery`).
2. **Update all repo slugs & transfer `conjecture-lab`**:
   ```bash
   conjecture-lab org migrate --org LBD-Literature-Based-Discovery
   gh repo transfer liubendou/conjecture-lab LBD-Literature-Based-Discovery
   git remote set-url origin git@github.com:LBD-Literature-Based-Discovery/conjecture-lab.git
   git add -A && git commit -m "chore(org): migrate to LBD-Literature-Based-Discovery" && git push
   ```
3. **Publish this profile to `LBD-Literature-Based-Discovery/.github`**:
   ```bash
   bash scripts/publish_org_profile.sh LBD-Literature-Based-Discovery
   ```
