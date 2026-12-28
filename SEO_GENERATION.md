# FAQ and social footer source

The approved Spanish and English FAQ fragments and social assets are stored in `seo_faq_content.json`. Edit this source for future FAQ revisions. The generator calls `seo_faq.py` after rendering; it keeps the footer's other content, links and tracking attributes and checks idempotence. A missing or ambiguous FAQ section fails the build instead of silently dropping content.

Build: `python3 tools/build_languages.py`.

Before publishing, run `python3 test_seo_faq.py` to verify both documents retain the approved questions and 3 social icons. The existing Worker bridge is a compatibility fallback only when the static pages have not yet been optimized. Do not overwrite generated FAQ sections with an old snapshot.
