#!/usr/bin/env python3
"""Verify publication over HTTP. This checks availability, not search-engine indexing."""

import argparse
from html.parser import HTMLParser
import json
import re
from urllib.error import URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser
import xml.etree.ElementTree as ET

CANONICAL = 'https://rragesh.github.io/'
WRITING_URL = CANONICAL + 'writing/'
TALKS_PREFIX = CANONICAL + 'talks/'
TALK_URLS = (
    TALKS_PREFIX + 'roscon-india-2023/',
    TALKS_PREFIX + 'ros-industrial-2022-manipulation-workshop/',
)
LINKEDIN = 'https://www.linkedin.com/in/ragesh-ramachandran/'
MEDIUM = 'https://rragesh.medium.com/'
SITEMAP_NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.canonicals = []
        self.schemas = []
        self.parts = None

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == 'meta':
            self.meta[attrs.get('name', attrs.get('property', ''))] = attrs.get('content', '')
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonicals.append(attrs.get('href'))
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.parts = []

    def handle_data(self, data):
        if self.parts is not None:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == 'script' and self.parts is not None:
            self.schemas.append(json.loads(''.join(self.parts)))
            self.parts = None


def validate_html(document, canonical, header_robots=''):
    page = Metadata()
    page.feed(document)
    errors = []
    if page.canonicals != [canonical]:
        errors.append('canonical URL missing or incorrect')
    directives = set(re.split(r'[\s,]+', (page.meta.get('robots', '') + ' ' + header_robots).lower()))
    if directives & {'noindex', 'none', 'nosnippet'}:
        errors.append('page is blocked from indexing or search snippets')
    if not page.meta.get('description') or page.meta.get('og:url') != canonical:
        errors.append('search metadata is missing or stale')
    nodes = [node for schema in page.schemas for node in schema.get('@graph', [])]
    if canonical in (CANONICAL, CANONICAL + 'about.html', CANONICAL + 'how-i-work.html'):
        expected_type = 'ProfilePage'
    elif canonical in (CANONICAL + 'work.html', WRITING_URL):
        expected_type = 'CollectionPage'
    elif canonical.startswith(TALKS_PREFIX):
        expected_type = 'VideoObject'
    elif canonical.startswith(WRITING_URL):
        expected_type = 'BlogPosting'
    else:
        expected_type = 'CreativeWork'
    if not any(node.get('@type') == expected_type for node in nodes):
        errors.append(f'{expected_type} structured data not published; the old site may still be live')
    person = next((node for node in nodes if node.get('@type') == 'Person' and node.get('@id') == CANONICAL + '#ragesh'), None)
    if not person:
        errors.append('Ragesh author identity is missing')
    elif (
        not person.get('jobTitle')
        or LINKEDIN not in person.get('sameAs', [])
        or MEDIUM not in person.get('sameAs', [])
    ):
        errors.append('Person structured data missing jobTitle or LinkedIn/Medium sameAs links')
    return errors


def fetch(url):
    request = Request(url, headers={'User-Agent': 'PortfolioPublicationCheck/1.0'})
    with urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise ValueError(f'HTTP {response.status}: {url}')
        return response.read().decode('utf-8'), response.headers


def resolve_sitemap_urls(sitemap_xml, base, fetch_fn=fetch):
    root = ET.fromstring(sitemap_xml)
    if root.tag == f'{SITEMAP_NS}sitemapindex':
        child_locs = [node.text for node in root.findall(f'.//{SITEMAP_NS}sitemap/{SITEMAP_NS}loc') if node.text]
        if not child_locs:
            raise ValueError('Sitemap index contains no child sitemaps')
        urls = []
        for child_url in child_locs:
            if not child_url.startswith(CANONICAL):
                raise ValueError(f'Unexpected child sitemap domain: {child_url}')
            child_xml, _ = fetch_fn(urljoin(base, urlsplit(child_url).path.lstrip('/')))
            child_root = ET.fromstring(child_xml)
            urls.extend(node.text for node in child_root.findall(f'.//{SITEMAP_NS}url/{SITEMAP_NS}loc') if node.text)
        return urls
    return [node.text for node in root.findall(f'.//{SITEMAP_NS}loc') if node.text]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default=CANONICAL, help='HTTP origin to check; canonicals must still use the production domain')
    args = parser.parse_args()
    base = args.base_url.rstrip('/') + '/'
    try:
        # Fail early and clearly when the fork changes have not been published.
        homepage, headers = fetch(base)
        errors = validate_html(homepage, CANONICAL, headers.get('X-Robots-Tag', ''))
        if errors:
            raise ValueError('Homepage: ' + '; '.join(errors))
        robots_text, _ = fetch(urljoin(base, 'robots.txt'))
        robots = RobotFileParser()
        robots.parse(robots_text.splitlines())
        allowed_sitemaps = {CANONICAL + 'sitemap-index.xml', CANONICAL + 'sitemap.xml'}
        advertised = robots.site_maps() or []
        if len(advertised) != 1 or advertised[0] not in allowed_sitemaps:
            raise ValueError('robots.txt does not advertise the canonical sitemap')
        sitemap_path = urlsplit(advertised[0]).path.lstrip('/')
        sitemap_text, _ = fetch(urljoin(base, sitemap_path))
        urls = resolve_sitemap_urls(sitemap_text, base)
        if CANONICAL not in urls or len(urls) != len(set(urls)):
            raise ValueError('Sitemap must include the homepage and contain no duplicates')
        for talk_url in TALK_URLS:
            if talk_url not in urls:
                raise ValueError(f'Sitemap must include watch page {talk_url}')
        if WRITING_URL not in urls or not any(url.startswith(WRITING_URL) and url != WRITING_URL for url in urls):
            raise ValueError('Sitemap must include Writing and its articles')
        for canonical in urls:
            if not canonical.startswith(CANONICAL):
                raise ValueError(f'Unexpected sitemap domain: {canonical}')
            for agent in ('Googlebot', 'bingbot', 'OAI-SearchBot', 'Claude-SearchBot', 'PerplexityBot'):
                if not robots.can_fetch(agent, canonical):
                    raise ValueError(f'{agent} blocked from {canonical}')
            if canonical == CANONICAL:
                continue
            document, headers = fetch(urljoin(base, urlsplit(canonical).path.lstrip('/')))
            errors = validate_html(document, canonical, headers.get('X-Robots-Tag', ''))
            if errors:
                raise ValueError(canonical + ': ' + '; '.join(errors))
        print(f'Publication verified: {len(urls)} canonical pages, structured identities, sitemap, and crawler access. Search-engine indexing is not measured by this check.')
        return 0
    except (URLError, ValueError, ET.ParseError) as error:
        print(f'Publication check failed: {error}')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
