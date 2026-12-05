import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const config = JSON.parse(readFileSync('vercel.json', 'utf8'));
const robots = readFileSync('static/robots.txt', 'utf8');
const sitemap = readFileSync('static/sitemap.xml', 'utf8');
const home = readFileSync('static/index.html', 'utf8');
const guide = readFileSync('static/geo-faq.html', 'utf8');
const routes = config.routes;

test('root robots and sitemap resolve before app or API catchalls', () => {
  assert.equal(routes[0].src, String.raw`^/robots\.txt$`);
  assert.equal(routes[0].dest, '/static/robots.txt');
  assert.equal(routes[1].src, String.raw`^/sitemap\.xml$`);
  assert.equal(routes[1].dest, '/static/sitemap.xml');
  assert.equal(routes[0].headers['Content-Type'], 'text/plain; charset=utf-8');
  assert.equal(routes[1].headers['Content-Type'], 'application/xml; charset=utf-8');
  assert.ok(routes.some(x => x.src === '/api/(.*)' && x.dest === 'app.py'));
  assert.ok(routes.some(x => x.src === '/(.*)' && x.dest === 'app.py'));
  assert.ok(config.crons.length >= 2);
});

test('robots excludes sensitive routes without removing public sitemap', () => {
  assert.match(robots, /^User-agent: \*/m);
  assert.match(robots, /^Disallow: \/api\//m);
  assert.match(robots, /^Disallow: \/dashboard/m);
  assert.match(robots, /^Disallow: \/static\/newsletter-admin\.html/m);
  assert.match(robots, /^Sitemap: https:\/\/lawygo\.lexid\.site\/sitemap\.xml$/m);
});

test('sitemap only includes explicitly public canonical pages', () => {
  const urls = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(x => x[1]);
  assert.deepEqual(urls, [
    'https://lawygo.lexid.site/',
    'https://lawygo.lexid.site/static/geo-faq.html',
  ]);
  assert.ok(home.includes('rel="canonical" href="https://lawygo.lexid.site/"'));
  assert.ok(guide.includes('rel="canonical" href="https://lawygo.lexid.site/static/geo-faq.html"'));
});

test('admin page remains noindex and is excluded from sitemap', () => {
  const admin = readFileSync('static/newsletter-admin.html', 'utf8');
  assert.match(admin, /noindex/i);
  assert.ok(!sitemap.includes('newsletter-admin'));
  assert.ok(!sitemap.includes('/api/'));
});
