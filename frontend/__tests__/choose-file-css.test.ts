import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, test } from "vitest";

/*
 * Story 2.5 CSS contract (D10, FC18). jsdom applies no CSS, so globals.css is read as text.
 * Layout and wrapping are checked in a browser (FC23).
 */
const css = readFileSync(resolve(__dirname, "../app/globals.css"), "utf8").replace(/\r\n/g, "\n");
const START = "/* --- Story 2.5:";
const END = "/* --- Story 2.4:";
const section = css.slice(css.indexOf(START), css.indexOf(END)).replace(/\/\*[\s\S]*?\*\//g, "");

const EXPECTED: [string, string[]][] = [
  [".file-chip", [
    "display: flex",
    "align-items: center",
    "gap: var(--space-2)",
    "min-width: 0",
    "max-width: 100%",
    "min-height: var(--control-min-height)",
    "padding: var(--space-1) var(--space-3)",
    "background: var(--color-surface)",
    "border: var(--border-hairline) solid var(--color-border)",
    "border-radius: var(--radius-sm)",
  ]],
  [".file-chip__icon", ["flex: none", "color: var(--color-primary)"]],
  [".file-chip__text", ["min-width: 0", "overflow-wrap: anywhere"]],
  [".file-chip__name", [
    "margin: 0",
    "color: var(--color-text)",
    "font-size: var(--font-small-size)",
    "font-weight: var(--font-ui-weight)",
    "line-height: var(--font-small-line-height)",
  ]],
  [".file-chip__meta", [
    "margin: 0",
    "color: var(--color-text-muted)",
    "font-size: var(--font-caption-size)",
    "font-weight: var(--font-caption-weight)",
    "line-height: var(--font-caption-line-height)",
  ]],
  [".file-chip__problem", [
    "margin: 0",
    "font-size: var(--font-small-size)",
    "font-weight: var(--font-small-weight)",
    "line-height: var(--font-small-line-height)",
  ]],
  [".file-chip.file-chip-problem", ["background: var(--color-error-bg)", "border-color: var(--color-error-border)"]],
  [".file-chip-problem :is(.file-chip__icon, .file-chip__name, .file-chip__meta, .file-chip__problem)", [
    "color: var(--color-error-fg)",
  ]],
];

describe("the Story 2.5 section (FC18)", () => {
  test("it occurs once, before the Story 2.4 section, after the Story 1.15 rules", () => {
    expect(css.split(START)).toHaveLength(2);
    expect(css.indexOf(START)).toBeGreaterThan(css.indexOf(".error-state__detail {"));
    expect(css.indexOf(START)).toBeLessThan(css.indexOf(END));
  });

  test("it holds exactly the approved rules", () => {
    const rules = section
      .split("}")
      .filter((chunk) => chunk.trim() !== "")
      .map((chunk) => {
        const [selector, body] = chunk.split("{");
        return [selector.trim(), body.split(";").map((line) => line.trim()).filter((line) => line !== "")];
      });
    expect(rules).toEqual(EXPECTED);
  });

  test("tokens only, and nothing that cuts text off", () => {
    expect(section).not.toMatch(/#[0-9a-f]{3}|rgb|px|@|!important|hidden|ellipsis|nowrap|clamp/i);
  });

  test("the chip's classes occur nowhere else", () => {
    expect(css.replace(css.slice(css.indexOf(START), css.indexOf(END)), "")).not.toContain("file-chip");
  });
});
