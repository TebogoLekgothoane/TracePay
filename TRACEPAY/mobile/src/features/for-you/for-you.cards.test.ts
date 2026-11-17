import type {
  LeakDetection,
  LeakDetectionResult,
} from "../leak-intelligence/leak-intelligence.types";
import {
  buildForYouCards,
  FOR_YOU_FEED_LIMIT,
  visibleForYouCards,
} from "./for-you.cards";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) {
    throw new Error(message);
  }
}

function test(name: string, run: () => void) {
  try {
    run();
    console.log(`✓ ${name}`);
  } catch (error) {
    console.error(`✗ ${name}`);
    throw error;
  }
}

function leak(id: string, monthly: number, extra: Partial<LeakDetection> = {}): LeakDetection {
  return {
    leak_id: id,
    fingerprint: `fp-${id}`,
    leak_type: "subscription_leak",
    title: `Finding ${id}`,
    description: `Description for ${id}.`,
    severity: "medium",
    confidence: 0.9,
    status: "active",
    estimated_monthly_impact: monthly,
    estimated_annual_impact: monthly * 12,
    impact_kind: "recurring",
    evidence: {},
    supporting_behavior_ids: [],
    supporting_feature_references: [],
    supporting_transactions: [],
    supporting_transaction_count: 3,
    detector_version: "test",
    detected_at: "2026-11-01T00:00:00Z",
    period_start: null,
    period_end: null,
    ...extra,
  };
}

function result(leaks: LeakDetection[]): LeakDetectionResult {
  return {
    user_id: "u",
    transaction_count: 10,
    period_start: null,
    period_end: null,
    detector_version: "test",
    leaks,
    questions: [],
    questions_not_shown: 0,
  };
}

test("no analysis or no findings gives no cards, never placeholders", () => {
  assert(buildForYouCards(null).length === 0, "null result");
  assert(buildForYouCards(undefined).length === 0, "undefined result");
  assert(buildForYouCards(result([])).length === 0, "no findings");
});

test("cards come from open findings, biggest monthly cost first", () => {
  const cards = buildForYouCards(result([leak("a", 50), leak("b", 300), leak("c", 120)]));
  assert(cards.map((card) => card.id).join() === "fp-b,fp-c,fp-a", "ordered by impact");
  assert(cards[0]?.title === "Finding b", "uses the finding's own title");
  assert(cards[0]?.href === "/leak/fp-b", "links to the finding");
});

test("closed findings never appear", () => {
  const cards = buildForYouCards(
    result([leak("open", 100), leak("done", 900, { status: "resolved" })]),
  );
  assert(cards.length === 1 && cards[0]?.id === "fp-open", "only the open finding");
});

test("a recognised merchant gets its real logo, an unknown one gets none", () => {
  const cards = buildForYouCards(
    result([
      leak("n", 200, { evidence: { merchant_display_name: "Netflix" } }),
      leak("x", 100, { evidence: { merchant_display_name: "Zzqx Unknown Co" } }),
    ]),
  );
  assert(cards[0]?.brands[0]?.logoDomain === "netflix.com", "Netflix logo");
  assert(cards[1]?.brands.length === 0, "no invented logo");
});

test("feed keeps the first three undismissed cards", () => {
  const cards = buildForYouCards(
    result([leak("a", 400), leak("b", 300), leak("c", 200), leak("d", 100)]),
  );
  const visible = visibleForYouCards(cards, []);
  assert(visible.length === FOR_YOU_FEED_LIMIT, "caps the feed");
  assert(visible[0]?.id === "fp-a", "keeps ranked order");
});

test("ignored cards drop out and the next card fills the feed", () => {
  const cards = buildForYouCards(
    result([leak("a", 400), leak("b", 300), leak("c", 200), leak("d", 100)]),
  );
  const visible = visibleForYouCards(cards, ["fp-a"]);
  assert(visible.every((card) => card.id !== "fp-a"), "hides the ignored card");
  assert(visible.some((card) => card.id === "fp-d"), "promotes the next card");
  assert(visible.length === FOR_YOU_FEED_LIMIT, "keeps the feed limit");
});

test("an all-ignored feed is empty and unsafe limits are clamped", () => {
  const cards = buildForYouCards(result([leak("a", 100)]));
  assert(visibleForYouCards(cards, ["fp-a"]).length === 0, "hides the section");
  assert(visibleForYouCards(cards, [], -2).length === 0, "clamps negative limits");
});
