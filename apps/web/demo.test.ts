import { describe, expect, it } from "vitest";

import { FLAGSHIP_DEMO_ISSUE, M1_PAGES, flagshipChecks } from "./demo";

describe("flagship demo narrative", () => {
  it("tracks the deterministic discount==100% issue", () => {
    expect(FLAGSHIP_DEMO_ISSUE.id).toBe(142);
    expect(FLAGSHIP_DEMO_ISSUE.repo).toBe("forgeos-demo-target");
    expect(FLAGSHIP_DEMO_ISSUE.endpoint).toBe("POST /api/orders");
  });

  it("reports every verification gate as done with labels", () => {
    const checks = flagshipChecks();
    expect(checks.length).toBeGreaterThan(0);
    for (const c of checks) {
      expect(c.label.length).toBeGreaterThan(0);
      expect(c.done).toBe(true);
    }
    expect(checks.some((c) => c.label === "Security scan" && c.detail === "0 findings")).toBe(true);
  });

  it("lists the M1 page shells", () => {
    expect(M1_PAGES.length).toBeGreaterThan(0);
  });
});
