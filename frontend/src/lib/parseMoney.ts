/** Best-effort parse of LLM-generated money strings like "$250k", "$1.2M", "$45,000" into a number. */
export function parseMoneyToNumber(input?: string): number | null {
  if (!input) return null;
  const match = input.replace(/,/g, "").match(/(-?\d+(\.\d+)?)\s*([kKmMbB])?/);
  if (!match) return null;
  const value = parseFloat(match[1]);
  if (Number.isNaN(value)) return null;
  const suffix = match[3]?.toLowerCase();
  const multiplier = suffix === "k" ? 1_000 : suffix === "m" ? 1_000_000 : suffix === "b" ? 1_000_000_000 : 1;
  return value * multiplier;
}

export function formatCompactCurrency(value: number): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    notation: "compact",
    maximumFractionDigits: 1,
  }).format(value);
}
