// Run in the page before printing a PDF. Links to other views of this edition point at
// the published edition when one is configured; otherwise they become plain text, so
// the PDF never carries the builder's private origin or a local file path.
({ publishedUrl, viewPages }) => {
  for (const link of document.querySelectorAll('article a[href]')) {
    if (link.origin !== location.origin) continue;
    const page = link.pathname.replace(/^\//, '');
    if (page === location.pathname.replace(/^\//, '')) continue;
    if (publishedUrl && viewPages.includes(page)) {
      link.href = new URL(page + link.hash, publishedUrl).href;
      continue;
    }
    link.replaceWith(...link.childNodes);
  }
}
