// Answer-check values for the "Check your answer" box, built from the answer key's front matter.
// Kept out of the question page's HTML so the page itself shows no answers.
import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { slugOf } from '../../../lib/url';

export async function getStaticPaths() {
  const keys = await getCollection('answerKeys');
  return keys.map((k) => ({ params: { slug: slugOf(k.data.problem) }, props: { check: k.data.check } }));
}
export const GET: APIRoute = ({ props }) =>
  new Response(JSON.stringify({ check: props.check }), { headers: { 'Content-Type': 'application/json' } });
