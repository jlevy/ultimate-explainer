# Publish to GitHub Pages

Use this optional recipe to prepare a Pages preview or publish a verified edition.
Start with the checked bundle, destination repository and path, and the intended
visibility. Confirm permission before changing site settings, pushing publication files,
or deploying.

1. Inspect the current Pages publishing source and preserve existing routes.
   Stage the files cleared for publication in a fresh directory, including the reading
   views, downloads, and assets.
   Keep working materials and private data outside the staged artifact.
   For an unlisted public edition, omit it from indexes and sitemaps and set `noindex`
   on the HTML. Treat any public URL as public.
2. Serve the staging output under the final base path.
   Check internal routes, tabs, citations, and download targets.
   Provide this preview when the user has asked for staging only.
3. For an authorized deployment, reuse the existing workflow or use the
   [GitHub Pages custom workflow](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
   with a scoped deployment job.
   An artifact-based workflow publishes the entire host site.
   Assemble it with the new edition, verify representative existing routes, and publish
   those checked bytes.
   For branch-based publishing, limit changes to the approved paths.
   Preserve the last known good site for rollback.
4. Check the deployment result and verify the live article, PDF, and other selected
   downloads against the tested files.
   Record the deployed revision and return the live article and links to the formats
   built.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
