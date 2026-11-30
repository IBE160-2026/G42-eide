import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, test } from "vitest";

/*
 * Story 2.4 CSS contract (D8, RS17). jsdom applies no CSS, so globals.css is read as text.
 * Layout, focus and wrapping are checked in a browser (RS19).
 */
const css = readFileSync(resolve(__dirname, "../app/globals.css"), "utf8").replace(/\r\n/g, "\n");
const START = "/* --- Story 2.4:";
const END = "/* --- Story 1.16:";
const section = css.slice(css.indexOf(START), css.indexOf(END)).replace(/\/\*[\s\S]*?\*\//g, "");

const BOX = [
  "max-width: 100%",
  "min-height: var(--control-min-height)",
  "padding: 0 var(--space-3)",
  "font-size: var(--font-settings-value-size)",
  "font-weight: var(--font-settings-value-weight)",
  "line-height: var(--font-settings-value-line-height)",
  "background: var(--color-surface)",
  "color: var(--color-text)",
  "border: var(--border-hairline) solid var(--color-border)",
  "border-radius: var(--radius-md)",
];
const GUIDANCE = [
  "margin: var(--space-4) 0 0",
  "color: var(--color-text-muted)",
  "font-size: var(--font-body-size)",
  "font-weight: var(--font-body-weight)",
  "line-height: var(--font-body-line-height)",
];
const EXPECTED: [string, string[]][] = [
  [".notice-link", ["color: inherit", "text-decoration: underline"]],
  ['.notice-link > [aria-hidden="true"]', ["white-space: pre"]],
  [".settings-field input", BOX],
  [".settings-field input::placeholder", ["color: var(--color-text-muted)", "opacity: 1"]],
  [".real-guidance", GUIDANCE],
];

function parse(text: string): [string, string[]][] {
  return text
    .split("}")
    .filter((chunk) => chunk.trim() !== "")
    .map((chunk) => {
      const [selector, body] = chunk.split("{");
      return [selector.trim(), body.split(";").map((line) => line.trim()).filter((line) => line !== "")];
    });
}

describe("the Story 2.4 section (RS17)", () => {
  test("it occurs once, before the Story 1.16 section, after the Story 1.15 rules", () => {
    expect(css.split(START)).toHaveLength(2);
    expect(css.split(END)).toHaveLength(2);
    expect(css.indexOf(START)).toBeGreaterThan(css.indexOf(".error-state__detail {"));
    expect(css.indexOf(START)).toBeLessThan(css.indexOf(END));
  });

  test("it holds exactly the approved rules", () => {
    expect(parse(section)).toEqual(EXPECTED);
  });

  test("tokens only: no colour or pixel literal, at-rule or !important", () => {
    expect(section).not.toMatch(/#[0-9a-f]{3}|rgb|px|@|!important/i);
  });

  test("the new selectors occur nowhere else", () => {
    const rest = css.replace(css.slice(css.indexOf(START), css.indexOf(END)), "");
    for (const selector of [".notice-link", ".settings-field input", ".real-guidance"]) {
      expect(rest).not.toContain(selector);
    }
  });

  test("the input has the same box as the select", () => {
    const select = parse(css.slice(css.indexOf(".settings-field select {"), css.indexOf("/* Disabled demo selects")));
    expect(select[0][1]).toEqual(BOX);
  });

  test("the guidance looks like the demo guidance", () => {
    const from = css.indexOf(".demo-guidance {");
    expect(parse(css.slice(from, css.indexOf("}", from) + 1))[0][1]).toEqual(GUIDANCE);
  });
});
