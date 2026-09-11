/** ForgeOS M1 — flagship demo block + page shells.
 *  Full Next.js routes arrive with `npm install && npm run dev`; this module
 *  owns the demo narrative so the story stays consistent across pages.
 */

export type DemoCheck = { label: string; done: boolean; detail?: string };

export const FLAGSHIP_DEMO_ISSUE = {
  id: 142,
  title: "Orders fail when discount is exactly 100%",
  repo: "forgeos-demo-target",
  endpoint: "POST /api/orders",
};

export function flagshipChecks(): DemoCheck[] {
  return [
    { label: "Repository understanding", done: true },
    { label: "Relevant files", done: true, detail: "orders.py, test_orders.py" },
    { label: "Root cause identified", done: true, detail: "division by (100 - discount)" },
    { label: "Regression test created", done: true },
    { label: "Patch generated", done: true },
    { label: "Tests", done: true, detail: "128 / 128" },
    { label: "Security scan", done: true, detail: "0 findings" },
    { label: "Review", done: true, detail: "PASS" },
  ];
}

export const M1_PAGES = [
  "Dashboard — runs, repos, verification, cost",
  "Repository — Overview / Code / Issues / Agent Runs",
  "Task — plan → activity → tools → diff → tests → verification",
  "Run — real-time SSE event stream",
] as const;
