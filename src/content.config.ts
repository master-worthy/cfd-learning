// Front-matter schemas for every content type (PLAN.md, "Problem metadata" and
// "Built to grow into a full CFD learning site"). The build fails if a file breaks them.
import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const track = z.enum(['A', 'B', 'C', 'S']);
const badge = z.enum(['pending', 'pass', 'amber', 'published', 'guide', 'na']);
const competency = z.string().regex(/^C(1[0-2]|[1-9])$/, 'Competency codes are C1–C12');

/** Question page: src/content/problems/L<n>/P<nn>-<name>/index.md */
const problems = defineCollection({
  loader: glob({ pattern: '**/index.md', base: './src/content/problems' }),
  schema: z.object({
    type: z.literal('problem').default('problem'),
    id: z.string().regex(/^(L([1-9]|1[0-6])-P\d{2}|CERT-\d)$/, 'Problem ids look like L1-P01 or CERT-1'),
    title: z.string(),
    level: z.union([z.number().int().min(1).max(16), z.literal('CERT')]),
    domain: z.array(z.string()).default(['fluid']),
    physics: z.array(z.string()),
    competencies: z.array(competency),
    topics: z.array(z.string()).default([]),
    time: z.string(),
    difficulty: z.number().int().min(1).max(5),
    tracks: z.array(track),
    source: z.object({ name: z.string(), doi: z.string().optional(), url: z.string().url().optional() }),
    badges: z.object({
      answer: badge, fluent_paths: badge, fluent_script: badge, esi: badge, foundation: badge,
      results: z.number().int().min(0),
    }),
    notes: z.record(z.string(), z.string()).optional(), // optional explanation per badge (amber / pending reasons)
    fluent_student_ok: z.boolean(),
    downloads: z.array(z.object({
      file: z.string(), label: z.string(), tracks: z.array(z.union([track, z.literal('Script'), z.literal('all')])),
      type: z.string().optional(), note: z.string().optional(),
    })).default([]),
    check: z.array(z.object({ key: z.string(), label: z.string(), unit: z.string().optional() })).default([]),
    related: z.array(z.string()).default([]),
    added: z.coerce.date().optional(),
    draft: z.boolean().default(false),
  }),
});

/** Answer key tab: answer-key.mdx next to index.md. `check` holds the values the answer-check box compares against. */
const answerKeys = defineCollection({
  loader: glob({ pattern: '**/answer-key.mdx', base: './src/content/problems' }),
  schema: z.object({
    problem: z.string(),
    check: z.array(z.object({
      key: z.string(), value: z.number(), tolerance: z.number(), mode: z.enum(['abs', 'rel']).default('abs'),
      note: z.string().optional(),
    })).default([]),
  }),
});

/** Solution tab: solution.mdx next to index.md. */
const solutions = defineCollection({
  loader: glob({ pattern: '**/solution.mdx', base: './src/content/problems' }),
  schema: z.object({ problem: z.string(), steps: z.array(z.string()).default([]) }),
});

/** Practitioner results: results/*.yaml (PLAN.md, "What a result contains"). */
const results = defineCollection({
  loader: glob({ pattern: '**/results/*.{yaml,yml}', base: './src/content/problems' }),
  schema: z.object({
    problem: z.string(),
    contributor: z.string(),
    date: z.coerce.date(),
    software: z.string(),
    track: track,
    mesh: z.string(),
    values: z.record(z.string(), z.number()),
    deviation_from_key: z.string(),
    first_attempt_issue: z.string().optional(),
    time_spent: z.string().optional(),
    screenshots: z.array(z.string()).optional(),
  }),
});

/** Shared pages and notes: start, methods, learn, resources, about. One scheme for every type. */
const pageSchema = z.object({
  title: z.string(),
  description: z.string().optional(),
  type: z.enum(['note', 'page', 'video', 'pdf']).default('page'),
  topics: z.array(z.string()).default([]),
  level: z.union([z.number().int(), z.literal('CERT')]).optional(),
  related: z.array(z.string()).default([]),
  order: z.number().default(100),
  status: z.enum(['draft', 'ready']).default('ready'),
});
const pages = defineCollection({
  loader: glob({ pattern: '{start,methods,learn,resources,about}/**/*.{md,mdx}', base: './src/content' }),
  schema: pageSchema,
});

const blog = defineCollection({
  loader: glob({ pattern: '**/*.{md,mdx}', base: './src/content/blog' }),
  schema: z.object({
    title: z.string(), date: z.coerce.date(), description: z.string().optional(),
    type: z.literal('post').default('post'), topics: z.array(z.string()).default([]),
  }),
});

export const collections = { problems, answerKeys, solutions, results, pages, blog };
