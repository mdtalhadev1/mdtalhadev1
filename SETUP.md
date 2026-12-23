# Install the fidelity edition

This edition uses separately linked visual panels for the approved warm graphite, ivory and orange design. It avoids GitHub's Markdown layout, table borders and default heading typography. GitHub still controls the outer README frame and may add tiny gaps between images; the graphic interior matches the approved visual. Project panels are individually clickable. The panels' text is static artwork; PROFILE-TEXT.md contains selectable text and alt descriptions provide accessibility. The GitHub stats and snake are separate real, generated SVGs, never screenshot content.

1. Back up your current README for profile repo `mdtalhadev1/mdtalhadev1` (if that is your username).
2. Extract this ZIP. Replace README.md, copy PROFILE-TEXT.md, assets/, scripts/ and .github/ into the profile repository's root. Do not nest them in a wrapper folder. Keep unrelated repo files. The .github directory can be hidden.
3. Ensure repo Settings → Actions → General permits GitHub Actions; the workflow needs contents: write for its bot commit.
4. Commit to the default branch.
5. Go to Actions → Refresh GitHub activity → Run workflow. Wait for a successful run. It will generate your actual contribution counts, streaks and animated snake, then commit the SVGs and update README.md automatically. It subsequently refreshes every day.
6. If the README shows only the activity link, this means the generation has not completed yet. Open the most recent Actions run and check the failing step. If a protected branch or organization policy blocks push, allow the workflow through the applicable approved mechanism.

The workflow uses the repository owner's actual account and GitHub's built-in GITHUB_TOKEN. Contribution visibility depends on the account and permissions. No access token needs to be pasted into the README. No fake or illustrative stats are included. The local preview uses the same image modules and will show the real activity once the generated assets are present in your downloaded copy.

If your username differs, update the static GitHub links in README.md, PROFILE-TEXT.md and preview.html. The activity workflow uses the repository owner automatically.
