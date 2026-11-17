import type { LeakDetection, LeakDetectionResult } from "../leak-intelligence/leak-intelligence.types";
import { merchantDisplayName } from "../leak-intelligence/leak-intelligence.format";
import { openLeakDetections } from "../leaks/potential-leaks.live";
import { resolveLogoDomainFromMerchantLabel } from "../transactions/merchant-logos";
import type { ForYouBrand, ForYouCard } from "./for-you.types";

export const FOR_YOU_FEED_LIMIT = 3;

const MAX_SUBTITLE_CHARS = 160;

function monthlyImpact(leak: LeakDetection): number {
  const value = Number(leak.estimated_monthly_impact);
  return Number.isFinite(value) && value > 0 ? value : 0;
}

function shorten(text: string): string {
  const clean = text.trim().replace(/\s+/g, " ");
  if (clean.length <= MAX_SUBTITLE_CHARS) return clean;
  const cut = clean.slice(0, MAX_SUBTITLE_CHARS);
  const sentenceEnd = cut.lastIndexOf(". ");
  return sentenceEnd > 40 ? cut.slice(0, sentenceEnd + 1) : `${cut.trimEnd()}…`;
}

function brandsFor(leak: LeakDetection): ForYouBrand[] {
  const name = merchantDisplayName(leak.evidence ?? {});
  const logoDomain = resolveLogoDomainFromMerchantLabel(name);
  return name && logoDomain ? [{ id: logoDomain, name, logoDomain }] : [];
}

/**
 * For You cards come only from the user's own open findings, biggest monthly cost first.
 * Nothing is invented: no findings means no cards.
 */
export function buildForYouCards(
  result: LeakDetectionResult | null | undefined,
): ForYouCard[] {
  return openLeakDetections(result)
    .map((leak) => ({ leak, id: leak.fingerprint || leak.leak_id }))
    .filter(({ id }) => Boolean(id))
    .sort((a, b) => monthlyImpact(b.leak) - monthlyImpact(a.leak))
    .map(({ leak, id }) => ({
      id,
      title: leak.title,
      subtitle: shorten(leak.description),
      actionLabel: "Review finding",
      href: `/leak/${id}`,
      brands: brandsFor(leak),
    }));
}

export function visibleForYouCards(
  cards: readonly ForYouCard[],
  dismissedIds: readonly string[],
  limit = FOR_YOU_FEED_LIMIT,
): ForYouCard[] {
  const dismissed = new Set(dismissedIds);
  const safeLimit = Number.isFinite(limit) ? Math.max(0, Math.floor(limit)) : 0;
  return cards.filter((card) => !dismissed.has(card.id)).slice(0, safeLimit);
}
