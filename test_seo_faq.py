"""Regression checks for rebuilt landing pages (standard library only)."""
from pathlib import Path
import json
import re
import unittest
from seo_faq import render

ROOT=Path(__file__).resolve().parent
PAGES=json.loads((ROOT/'seo_faq_content.json').read_text())

class SeoFAQTests(unittest.TestCase):
    def test_generated_pages(self):
        for url,page in PAGES.items():
            with self.subTest(url=url):
                target=ROOT/'dist'/('en/index.html' if url=='/en/' else 'index.html')
                source=target.read_text()
                self.assertIn(page['section'],source)
                for network in ('facebook','instagram','tiktok'):
                    self.assertEqual(len(re.findall(r'<a\b[^>]*data-ev-social="'+network+'"',source)),1)
                self.assertEqual(source.count('id="ev-footer-social-colors"'),1)
                self.assertEqual(render(render(source,page),page),render(source,page))
    def test_preserve_unrelated_footer_and_page(self):
        for url,page in PAGES.items():
            with self.subTest(url=url):
                sample=page['section']+'<footer><p>Future footer update</p><a href="https://example.org/">Other link</a></footer><main>Unrelated content</main>'
                result=render(sample,page)
                self.assertIn('Future footer update',result)
                self.assertIn('https://example.org/',result)
                self.assertIn('<main>Unrelated content</main>',result)
                for network in ('facebook','instagram','tiktok'):
                    self.assertEqual(len(re.findall(r'<a\b[^>]*data-ev-social="'+network+'"',result)),1)

if __name__=='__main__':
    unittest.main()
