# Install your profile

1. Use the public GitHub profile repository named exactly like your GitHub username (assumed here: `mdtalhadev1/mdtalhadev1`). Back up its current README before replacing it.
2. Extract the ZIP. Copy README.md, assets/, scripts/ and .github/ into the root of your profile repository. Keep the existing files you still need. Do not upload an extra wrapper folder. .github is hidden on many systems; include it.
3. Commit and push to the default branch.
4. In the repo, open Settings → Actions → General; ensure Actions are enabled and the workflow may write repository contents. If organizational restrictions or branch protections block bot pushes, adjust the permitted configuration or use an approved PR-based publishing process.
5. Open Actions → Refresh GitHub activity → Run workflow (select the default branch). On success it commits the activity SVGs, light/dark snake SVGs, and updated README. It refreshes once daily afterward.

No personal access token is required for the normal public-profile workflow; GitHub supplies GITHUB_TOKEN. Your privacy settings and token access govern visible contributions. No fabricated stats are stored. The package initially links to GitHub activity until the first successful workflow. If your actual username differs from mdtalhadev1, update the profile and project-source URLs in README.md and preview.html; workflow reads the actual repository owner automatically. Native README rendering will differ a little from the image concept because GitHub controls layout, fonts and theme.

The image assets are custom illustrative artwork extracted from the approved design, not actual app screenshots. To inspect/replace them, open assets/.

## Refined design preview

Open `preview.html` locally after extracting the ZIP to see the spacious editorial layout, warm graphite design, two-column focus and individual artwork. The HTML preview is optional; GitHub does not load its CSS into README.md. The README is built with supported GitHub Markdown/HTML, so GitHub theme and browser width will influence the result.

After the first successful GitHub Actions run, pull/download the updated repository to see the generated statistics and snake in the local preview too. The preview deliberately displays no invented metrics or sample contribution graph.
