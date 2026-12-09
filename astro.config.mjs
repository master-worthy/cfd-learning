// @ts-check
import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import rehypeDecisionTable from './src/lib/rehype-decision-table.mjs';

// GitHub Pages: the deploy workflow sets SITE_URL and BASE_PATH from actions/configure-pages.
// Locally the site runs at /cfd-learning/ so links behave the same as on Pages.
const site = process.env.SITE_URL || 'https://example.github.io';
const base = process.env.BASE_PATH !== undefined ? (process.env.BASE_PATH || '/') : '/cfd-learning';   // empty base_path = user or org site at the root

export default defineConfig({
  site,
  base,
  output: 'static',
  trailingSlash: 'always',
  integrations: [mdx()],
  markdown: {
    remarkPlugins: [remarkMath],
    rehypePlugins: [rehypeKatex, rehypeDecisionTable],
    shikiConfig: { themes: { light: 'github-light', dark: 'github-dark' } },
  },
});
