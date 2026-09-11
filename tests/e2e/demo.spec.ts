import { describe, expect, it } from "vitest";
import { FLAGSHIP_DEMO_ISSUE, flagshipChecks } from "../../apps/web/demo";

describe("flagship demo narrative", () => {
  it("names the discount-100% issue", () => {
    expect(FLAGSHIP_DEMO_ISSUE.title).toMatch(/100%/);
  });
  it("shows an all-green evidence checklist", () => {
    expect(flagshipChecks().every((c) => c.done)).toBe(true);
  });
});
