---
type: is
id: is-01m8v4hqdjg6g851wwqrpafbnq
title: Exact private references can be exempted as 'identifiers' through ref, title, and URL fields
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
created_at: 2026-12-02T10:24:34.738Z
updated_at: 2026-12-02T10:24:34.738Z
---
Round-4 review, F2 (records.py:1055-1075, 1061, 982). Whole values of ref/path/url/locator/version/fingerprint fields, URL path segments and source titles in unpublished public records become identifiers, and a register value equal to one is not looked for. I1: a sources.yaml title 'Re: Lemma 4 bound fails for n = 3' equal to request_ref; I2: a manifest input ref 'email from Jane Doe to the maintainers on 3 May'; I3: a URL slug vouching for the register sentence 'The bound in Lemma 4 fails for n = 3.' Each promoted with one warning. Requires private text in a public record's identifier field (already public in that record). Fix: identifier-shaped values only (no internal whitespace; slugs of at most ~3 words); titles only for sources with a public url and no local_path; identifiers never exempt prose fields or body sentences.
