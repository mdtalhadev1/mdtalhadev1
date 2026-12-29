# Install and enable total GitHub stats

The brown / graphite profile theme is unchanged. The bundled SVG is an actual public snapshot until the first authenticated refresh.

## 1. Create a read-only owner token

1. Open [Fine-grained personal access tokens](https://github.com/settings/personal-access-tokens/new).
2. Name: `GitHub Profile Stats`.
3. Resource owner: `mdtalhadev1`.
4. Repository access: **All repositories** (so current and future owned private repositories are included).
5. Repository permissions: **Contents: Read-only** and **Metadata: Read-only** (Metadata is normally automatic). No write permission is needed.
6. Choose an expiry and generate the token. Store it safely; renew the secret when it expires.

The token must belong to your personal account. A fine-grained token tied to that account cannot cover every organization-owned repository. Organization data is included in contribution totals only insofar as GitHub grants visibility. Repository and language aggregates cover your personally owned, token-accessible repos. If fine-grained token GraphQL access is unsupported for your account, consult GitHub's token documentation; do not increase permissions unnecessarily.

## 2. Install the repository files

1. Extract this ZIP into your public `mdtalhadev1/mdtalhadev1` profile repository root. Include the hidden `.github/workflows/refresh-profile.yml` directory; retain unrelated files.
2. In that repository open **Settings → Secrets and variables → Actions → New repository secret**.
3. Name: `PROFILE_STATS_TOKEN`. Value: paste the token there, not into the README, code, a commit, or chat.
4. Commit and push the files to the default branch.
5. Open **Actions → Refresh GitHub activity → Run workflow**. On success, the card will switch to **Public + private**, and show lifetime contribution counts and all accessible owned-repository stats. It refreshes daily around 03:23 UTC.

The workflow uses the personal token for reads only and the built-in `GITHUB_TOKEN` to commit the generated SVG files. If branch protection blocks the push, configure the repository's applicable approved rule for the bot.

## What gets published

The public profile will display combined totals for private and public data:
- Lifetime GitHub contribution and eligible commit-contribution counts, across all years since account creation (token-visible).
- Number of owned public and private repositories, combined stars.
- Language percentages calculated from reported code bytes in owned public and private non-fork repos, including the profile repository. They are not a proficiency score.
- Past-year contribution calendar and streaks.

Private repository names, URLs, file contents, individual commit messages and token values are **not published**. Aggregate counts, language names/percentages and daily contribution counts are intentionally public once the workflow runs. Only enable this if you want them publicly visible.

GitHub's contribution rules apply (e.g. qualifying commits on default or gh-pages branches tied to your account). Commit contributions are not a raw count of every commit on every branch. The contribution calendar may include anonymized restricted contributions that cannot be classified as commits by the token. Restricted or unauthorized organization details cannot be recovered. Repository count includes forks but language bytes exclude them.

If there is no owner token on first run, a public snapshot is used. A missing or failing token after a combined refresh preserves the last combined SVG instead of silently replacing totals with public-only numbers. To stop publishing aggregates, remove the secret and replace both generated SVGs with a public snapshot; old commits may still contain published aggregates.

No external stats provider or third-party action receives the private owner token.
