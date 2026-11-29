import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, test } from "vitest";

/*
 * Story 1.21: the CSS contract for the heading row (D2; matrix rows BR1–BR4). jsdom does not
 * apply globals.css, so it is read as text, as in quiz-css.test.ts. These tests check the CSS
 * text only; wrapping, alignment, reflow and focus visibility are the manual checks MB2–MB5.
 *
 * - Comments are removed before anything is matched, so a selector named only in a comment
 *   never satisfies a check; BR1 also reads the raw text for the section comment.
 * - The Story 1.21 section runs from `.demo-results-header {` to the end of the file and holds
 *   exactly that one rule.
 *
 * The parsing uses plain string operations (no escaped regular expressions).
 */

const CRLF = String.fromCharCode(13) + String.fromCharCode(10);
const LF = String.fromCharCode(10);

function stripComments(text: string): string {
  let out = "";
  let i = 0;
  while (i < text.length) {
    const start = text.indexOf("/*", i);
    if (start === -1) {
      out += text.slice(i);
      break;
    }
    out += text.slice(i, start);
    const end = text.indexOf("*/", start + 2);
    i = end === -1 ? text.length : end + 2;
  }
  return out;
}

const css = readFileSync(resolve(__dirname, "../app/globals.css"), "utf8").split(CRLF).join(LF);
const rules = stripComments(css);
const SECTION_ANCHOR = ".demo-results-header {";
const PREVIOUS_RULE = ".quiz-item__answer-text {";
const SECTION_COMMENT = "/* --- Story 1.21:";

interface Rule {
  /** Everything before the rule's `{`, trimmed. */
  selector: string;
  /** The last line of `selector`, trimmed (used only to find `:root` in the whole file). */
  lastLine: string;
  body: string;
}

/** `selector { body }` chunks of a CSS text, split at every `}`. */
function parseRules(text: string): Rule[] {
  const parsed: Rule[] = [];
  for (const chunk of text.split("}")) {
    const open = chunk.lastIndexOf("{");
    if (open === -1) continue;
    const selector = chunk.slice(0, open).trim();
    const lines = selector.split(LF);
    parsed.push({ selector, lastLine: lines[lines.length - 1].trim(), body: chunk.slice(open + 1) });
  }
  return parsed;
}

/** The declarations of a rule body as an ordered list of [property, value]. */
function declarations(body: string): Array<[string, string]> {
  return body
    .split(";")
    .map((part) => part.trim())
    .filter((part) => part !== "")
    .map((part) => {
      const colon = part.indexOf(":");
      return [part.slice(0, colon).trim(), part.slice(colon + 1).trim()] as [string, string];
    });
}

function count(text: string, part: string): number {
  return text.split(part).length - 1;
}

/** The Story 1.21 section: from `.demo-results-header {` to the end of the file (comments removed). */
function section(): string {
  const start = rules.indexOf(SECTION_ANCHOR);
  expect(start, "the Story 1.21 section starts with .demo-results-header {").toBeGreaterThan(0);
  return rules.slice(start);
}

function rule(selector: string): Rule {
  const found = parseRules(rules).filter((candidate) => candidate.selector === selector);
  expect(found, `${selector} rule exists exactly once`).toHaveLength(1);
  return found[0];
}

describe("the Story 1.21 heading-row CSS (BR1–BR4)", () => {
  test("placement: once, directly after .quiz-item__answer-text, last in the file, after its section comment (BR1)", () => {
    expect(count(rules, SECTION_ANCHOR), ".demo-results-header { occurs once").toBe(1);
    const previous = rules.indexOf(PREVIOUS_RULE);
    expect(previous, "the last Story 1.20 rule exists").toBeGreaterThan(0);
    const previousClose = rules.indexOf("}", previous);
    const start = rules.indexOf(SECTION_ANCHOR);
    expect(start, "the row rule comes after .quiz-item__answer-text").toBeGreaterThan(previousClose);
    expect(rules.slice(previousClose + 1, start).trim(), "only whitespace before the row rule").toBe("");
    const close = rules.indexOf("}", start);
    expect(close, "the row rule closes").toBeGreaterThan(start);
    expect(rules.slice(close + 1).trim(), "only whitespace after the row rule").toBe("");
    // The raw text (comments kept): the section comment occurs once, between the two rules.
    expect(count(css, SECTION_COMMENT), "the Story 1.21 section comment occurs once").toBe(1);
    const comment = css.indexOf(SECTION_COMMENT);
    expect(comment).toBeGreaterThan(css.indexOf(PREVIOUS_RULE));
    expect(comment).toBeLessThan(css.indexOf(SECTION_ANCHOR));
  });

  test("exactly the approved declarations, in order; both tokens are defined (BR2)", () => {
    expect(declarations(rule(".demo-results-header").body)).toEqual([
      ["display", "flex"],
      ["flex-wrap", "wrap"],
      ["align-items", "baseline"],
      ["justify-content", "space-between"],
      ["gap", "var(--space-3) var(--space-4)"],
    ]);
    const root = parseRules(rules).filter((candidate) => candidate.lastLine === ":root");
    expect(root, ":root rule exists once").toHaveLength(1);
    const defined = new Set(declarations(root[0].body).map(([property]) => property));
    expect(defined.has("--space-3")).toBe(true);
    expect(defined.has("--space-4")).toBe(true);
  });

  test("the section adds nothing else; the heading and the secondary button are unchanged (BR3)", () => {
    const text = section();
    expect(text.includes("@"), "no at-rule in the Story 1.21 section").toBe(false);
    expect(text.includes("!important"), "no !important").toBe(false);
    expect(text.includes("outline"), "no outline").toBe(false);
    for (const raw of ["#", "rgb(", "hsl("]) expect(text.includes(raw), `no ${raw}`).toBe(false);
    const sectionRules = parseRules(text);
    expect(sectionRules.map((candidate) => candidate.selector)).toEqual([".demo-results-header"]);
    for (const [property] of declarations(sectionRules[0].body)) {
      expect(property.startsWith("--"), `no custom property: ${property}`).toBe(false);
      expect(property === "width" || property === "height", `no ${property}`).toBe(false);
    }
    expect(count(rules, ".demo-results-heading {"), ".demo-results-heading { occurs once").toBe(1);
    expect(count(rules, ".button-secondary {"), ".button-secondary { occurs once").toBe(1);
    expect(declarations(rule(".demo-results-heading").body)).toEqual([
      ["margin", "var(--space-4) 0 0"],
      ["color", "var(--color-text)"],
      ["font-size", "var(--font-demo-heading-size)"],
      ["font-weight", "var(--font-demo-heading-weight)"],
      ["line-height", "var(--font-demo-heading-line-height)"],
    ]);
  });

  test("no other rule names demo-results-header (BR4)", () => {
    const naming = parseRules(rules).filter((candidate) => candidate.selector.includes("demo-results-header"));
    expect(naming.map((candidate) => candidate.selector)).toEqual([".demo-results-header"]);
  });
});
