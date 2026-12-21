# Spanish and English landing page

Published hostname: https://queratocono.enlacevisual.com.mx/

Spanish source is dist/index.html and root scripts/JSON in dist/. English output is dist/en/. The dictionary is translations/en.json. Shared language-switcher CSS and JS are generated.

Update the Spanish published source and corresponding English dictionary entries, install lxml, then run: python3 tools/build_languages.py

Publish the complete dist/ directory. Legacy page generators outside dist/ may not include later published changes; reconcile them before use. Running this translation builder again is safe and does not duplicate selectors.

English uses /en/. Switching preserves section anchors and campaign attribution parameters. GTM-PXSVGBJC and GA4 G-54S89GD375 remain unchanged. Phone numbers, event tracking and test scoring are preserved. External blog articles remain in Spanish and are labeled accordingly.

Google review translations are identified. The dry-eye test retains its original limitations and keeps answers local. Existing illustration/report text embedded in images is preserved.
