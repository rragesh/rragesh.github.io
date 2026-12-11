import importlib.util
import json
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('publication', Path(__file__).parents[1] / 'scripts/check_live.py')
publication = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publication)
BASE = publication.CANONICAL


def page(canonical=BASE, kind='ProfilePage', person_overrides=None):
    person = {
        '@type': 'Person',
        '@id': BASE + '#ragesh',
        'name': 'Ragesh Ramachandran',
        'jobTitle': 'Robotics Engineer & Founder',
        'sameAs': [publication.LINKEDIN, publication.MEDIUM],
    }
    if person_overrides is not None:
        person.update(person_overrides)
    graph = {'@graph': [
        {'@type': kind},
        person,
    ]}
    return f'<link rel="canonical" href="{canonical}"><meta name="description" content="Robotics deployment"><meta property="og:url" content="{canonical}"><script type="application/ld+json">{json.dumps(graph)}</script>'


class PublicationTests(unittest.TestCase):
    def test_detects_old_site_even_when_http_succeeds(self):
        errors = publication.validate_html('<h1>Ragesh Ramachandran</h1>', BASE)
        self.assertTrue(any('old site' in error for error in errors))

    def test_accepts_published_profile(self):
        self.assertEqual(publication.validate_html(page(), BASE), [])

    def test_requires_person_job_title_and_sameas(self):
        errors = publication.validate_html(page(person_overrides={'jobTitle': ''}), BASE)
        self.assertIn('Person structured data missing jobTitle or LinkedIn/Medium sameAs links', errors)

    def test_accepts_journey_profile(self):
        for route in ('about.html', 'how-i-work.html'):
            with self.subTest(route=route):
                canonical = BASE + route
                self.assertEqual(publication.validate_html(page(canonical), canonical), [])

    def test_collection_pages_require_their_own_published_type(self):
        for route in ('work.html', 'writing/'):
            canonical = BASE + route
            with self.subTest(route=route):
                self.assertEqual(publication.validate_html(page(canonical, 'CollectionPage'), canonical), [])
                errors = publication.validate_html(page(canonical), canonical)
                self.assertTrue(any('CollectionPage structured data not published' in error for error in errors))

    def test_writing_article_requires_blog_posting(self):
        canonical = BASE + 'writing/ros-production-deployment/'
        self.assertEqual(publication.validate_html(page(canonical, 'BlogPosting'), canonical), [])
        errors = publication.validate_html(page(canonical, 'CollectionPage'), canonical)
        self.assertTrue(any('BlogPosting structured data not published' in error for error in errors))

    def test_talk_page_requires_video_object(self):
        canonical = BASE + 'talks/roscon-india-2023/'
        self.assertEqual(publication.validate_html(page(canonical, 'VideoObject'), canonical), [])
        errors = publication.validate_html(page(canonical, 'CollectionPage'), canonical)
        self.assertTrue(any('VideoObject structured data not published' in error for error in errors))

    def test_rejects_old_about_redirect(self):
        document = '<meta http-equiv="refresh" content="0;url=index.html#about">' + page()
        errors = publication.validate_html(document, BASE + 'about.html')
        self.assertIn('canonical URL missing or incorrect', errors)

    def test_rejects_header_and_html_indexing_blocks(self):
        for document, header in ((page(), 'noindex'), (page() + '<meta name="robots" content="none">', ''), (page(), 'nosnippet')):
            with self.subTest(header=header):
                self.assertTrue(any('blocked' in error for error in publication.validate_html(document, BASE, header)))

    def test_rejects_wrong_domain_canonical(self):
        errors = publication.validate_html(page('https://example.com/'), BASE)
        self.assertIn('canonical URL missing or incorrect', errors)

    def test_resolves_sitemap_index(self):
        index_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            f'<sitemap><loc>{BASE}sitemap-0.xml</loc></sitemap>'
            '</sitemapindex>'
        )
        child_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            f'<url><loc>{BASE}</loc></url>'
            f'<url><loc>{BASE}about.html</loc></url>'
            '</urlset>'
        )
        fetched = []

        def fake_fetch(url):
            fetched.append(url)
            return child_xml, {}

        urls = publication.resolve_sitemap_urls(index_xml, 'http://localhost:4321/', fetch_fn=fake_fetch)
        self.assertEqual(urls, [BASE, BASE + 'about.html'])
        self.assertEqual(fetched, ['http://localhost:4321/sitemap-0.xml'])


if __name__ == '__main__':
    unittest.main()
