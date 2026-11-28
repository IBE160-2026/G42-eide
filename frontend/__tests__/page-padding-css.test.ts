import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, test } from "vitest";

/*
 * Cross-story amendment NP (narrow page padding), matrix rows NP1–NP9: at viewport widths of
 * 480 CSS px or less, `.page` and `.app-header` use 16px side padding (`--space-4`); the header
 * keeps its 12px vertical padding (`--space-3`). jsdom does not apply globals.css, so it is read
 * as text, as in flashcards-css.test.ts and quiz-css.test.ts. These tests check the CSS text
 * only; they prove nothing about computed padding, alignment, reflow, wrapping, zoom, text
 * spacing or readability (manual checks MP1–MP8).
 *
 * - Comments are removed before anything is matched, so a selector named only in a comment
 *   never satisfies a check.
 * - The page-padding block is the FIRST `@media (max-width: 480px)` in the file, directly after
 *   the base `.page` rule; the Story 1.19 D3a block is the LAST one (CC-NP 1–3).
 * - NP6 is a structural text check of selector lists and declaration names, not a complete
 *   CSS semantic analyzer (amendment D3).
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

/** The approved query of both 480px blocks (this amendment's and Story 1.19 D3a). */
const MEDIA_QUERY = "@media (max-width: 480px)";
const REDUCED_MOTION_BLOCK = [
  "@media (prefers-reduced-motion: reduce) {",
  "  .loading-indicator__arc {",
  "    animation: none;",
  "  }",
  "}",
].join(LF);
const KEYFRAMES = "@keyframes loading-indicator-turn";
/** The first rule of each later story section (Stories 1.15–1.20). */
const STORY_ANCHORS = [
  ".demo-banner {",
  ".notice-info {",
  ".summary-text {",
  ".key-concepts {",
  ".button-secondary {",
  ".quiz-list {",
];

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

/** Every character except whitespace, lower-cased (to compare media queries loosely). */
function compact(text: string): string {
  return [...text].filter((ch) => ch.trim() !== "").join("").toLowerCase();
}

function isLetter(ch: string): boolean {
  return ch.toLowerCase() !== ch.toUpperCase();
}

/** The index of the `}` that closes the `{` at `open`. */
function matchingBrace(text: string, open: number): number {
  let depth = 0;
  for (let i = open; i < text.length; i++) {
    if (text[i] === "{") depth++;
    else if (text[i] === "}") {
      depth--;
      if (depth === 0) return i;
    }
  }
  return -1;
}

/** The text of the at-rule block starting at `start`, from its `@` to its closing `}`. */
function blockAt(start: number): string {
  const open = rules.indexOf("{", start);
  expect(open, "the block opens").toBeGreaterThan(start);
  const close = matchingBrace(rules, open);
  expect(close, "the block closes").toBeGreaterThan(open);
  return rules.slice(start, close + 1);
}

/** The page-padding block: the first `@media (max-width: 480px)`. */
function pagePaddingBlock(): string {
  const start = rules.indexOf(MEDIA_QUERY);
  expect(start, "the page-padding block exists").toBeGreaterThan(0);
  return blockAt(start);
}

/** The rules nested in an at-rule block, after checking the block has exactly that shape. */
function nestedRules(block: string): Rule[] {
  const outerOpen = block.indexOf("{");
  const inner = block.slice(outerOpen + 1, block.length - 1);
  expect(inner.includes("@"), "no at-rule nested in the block").toBe(false);
  expect(inner.slice(inner.lastIndexOf("}") + 1).trim(), "nothing after the last nested rule").toBe("");
  return parseRules(inner);
}

/**
 * Every at-rule in the file: an `@` followed by a letter (CSS at-keywords are case-insensitive),
 * as { keyword (lower-cased), prelude (the text up to its `{`, trimmed), at }.
 */
function atRules(): Array<{ keyword: string; prelude: string; at: number }> {
  const found: Array<{ keyword: string; prelude: string; at: number }> = [];
  let at = rules.indexOf("@");
  while (at !== -1) {
    if (at + 1 < rules.length && isLetter(rules[at + 1])) {
      let end = at + 1;
      while (end < rules.length && (isLetter(rules[end]) || rules[end] === "-")) end++;
      const open = rules.indexOf("{", at);
      found.push({
        keyword: rules.slice(at, end).toLowerCase(),
        prelude: rules.slice(at, open === -1 ? rules.length : open).trim(),
        at,
      });
    }
    at = rules.indexOf("@", at + 1);
  }
  return found;
}

/** The media queries whose condition is a `max-width` of 480px in any spelling (as FR13). */
function widthQueries480(): string[] {
  return atRules()
    .filter((rule) => rule.keyword === "@media")
    .map((rule) => rule.prelude)
    .filter((query) => {
      const flat = compact(query);
      const key = "max-width:";
      const at = flat.indexOf(key);
      if (at === -1) return false;
      const value = flat.slice(at + key.length, flat.indexOf(")", at));
      return value.endsWith("px") && Number(value.slice(0, -2)) === 480;
    });
}

/**
 * Every rule in the file, nested rules included. A rule's selector is the text after the last
 * `{`, `}` or `;` before the rule's own `{`, trimmed; its own declarations exclude those of
 * rules nested in it.
 */
function allRules(): Array<{ selector: string; properties: string[]; at: number }> {
  const found: Array<{ selector: string; properties: string[]; at: number }> = [];
  for (let open = rules.indexOf("{"); open !== -1; open = rules.indexOf("{", open + 1)) {
    let from = open - 1;
    while (from >= 0 && rules[from] !== "{" && rules[from] !== "}" && rules[from] !== ";") from--;
    const selector = rules.slice(from + 1, open).trim();
    const close = matchingBrace(rules, open);
    expect(close, `the rule ${selector} closes`).toBeGreaterThan(open);
    let own = "";
    for (let i = open + 1; i < close; i++) {
      if (rules[i] === "{") {
        i = matchingBrace(rules, i);
        own += ";";
        continue;
      }
      own += rules[i];
    }
    const properties = own
      .split(";")
      .map((part) => part.trim())
      .filter((part) => part.includes(":"))
      .map((part) => part.slice(0, part.indexOf(":")).trim().toLowerCase());
    found.push({ selector, properties, at: open });
  }
  return found;
}

/** Whether a selector names `className` as a whole class token (not `.page-link`, `.page_x`, `.page2`). */
function hasClassToken(selector: string, className: string): boolean {
  for (let at = selector.indexOf(className); at !== -1; at = selector.indexOf(className, at + 1)) {
    const next = selector[at + className.length];
    if (next === undefined) return true;
    if (next === "-" || next === "_" || isLetter(next) || (next >= "0" && next <= "9")) continue;
    return true;
  }
  return false;
}

function rootTokens(): Array<[string, string]> {
  const root = parseRules(rules).filter((candidate) => candidate.lastLine === ":root");
  expect(root, ":root rule exists once").toHaveLength(1);
  return declarations(root[0].body);
}

describe("the narrow-viewport page padding (amendment NP, NP1–NP9)", () => {
  test("exactly two 480px queries, both exact; three @media in total; @keyframes the only other at-rule (NP1)", () => {
    expect(widthQueries480(), "exactly two 480px max-width media queries, in any spelling").toEqual([
      MEDIA_QUERY,
      MEDIA_QUERY,
    ]);
    const found = atRules();
    const media = found.filter((rule) => rule.keyword === "@media");
    expect(media.map((rule) => rule.prelude), "exactly three @media at-rules, in order").toEqual([
      MEDIA_QUERY,
      "@media (prefers-reduced-motion: reduce)",
      MEDIA_QUERY,
    ]);
    expect(
      found.filter((rule) => rule.keyword !== "@media").map((rule) => rule.prelude),
      "the only other at-rule is the existing @keyframes",
    ).toEqual([KEYFRAMES]);
    expect(count(rules, REDUCED_MOTION_BLOCK), "the reduced-motion block is unchanged").toBe(1);
  });

  test("the block comes directly after the base .page rule, before the form-control rule and every story section (NP2)", () => {
    const pageAt = rules.indexOf(".page {");
    expect(pageAt, "the base .page rule exists").toBeGreaterThan(0);
    const pageClose = rules.indexOf("}", pageAt);
    const first = rules.indexOf(MEDIA_QUERY);
    expect(first, "the page-padding block follows the base .page rule").toBeGreaterThan(pageClose);
    expect(rules.slice(pageClose + 1, first).trim(), "only whitespace between .page and the block").toBe("");
    const blockEnd = first + pagePaddingBlock().length;
    const buttonAt = rules.indexOf("button,");
    expect(buttonAt, "the form-control rule exists").toBeGreaterThan(0);
    expect(blockEnd, "the block ends before the first button,").toBeLessThan(buttonAt);
    for (const anchor of STORY_ANCHORS) {
      const at = rules.indexOf(anchor);
      expect(at, `${anchor} exists`).toBeGreaterThan(0);
      expect(blockEnd, `the block lies before ${anchor}`).toBeLessThan(at);
    }
  });

  test("the block holds exactly .page { padding-inline: var(--space-4) } then .app-header { padding: var(--space-3) var(--space-4) } (NP3)", () => {
    const block = pagePaddingBlock();
    expect(block.slice(0, block.indexOf("{")).trim(), "exactly the approved query").toBe(MEDIA_QUERY);
    expect(count(block, "{"), "an outer block with exactly two nested rules").toBe(3);
    expect(count(block, "}"), "an outer block with exactly two nested rules").toBe(3);
    const nested = nestedRules(block);
    expect(nested.map((rule) => rule.selector)).toEqual([".page", ".app-header"]);
    expect(declarations(nested[0].body)).toEqual([["padding-inline", "var(--space-4)"]]);
    expect(declarations(nested[1].body)).toEqual([["padding", "var(--space-3) var(--space-4)"]]);
  });

  test(".page { and .app-header { occur twice each; the base rules are unchanged (NP4)", () => {
    expect(count(rules, ".page {"), ".page { occurs twice: the base rule and the NP3 rule").toBe(2);
    expect(count(rules, ".app-header {"), ".app-header { occurs twice: the base rule and the NP3 rule").toBe(2);
    const first = rules.indexOf(MEDIA_QUERY);
    expect(rules.indexOf(".page {"), "the first .page { is the base rule").toBeLessThan(first);
    expect(rules.indexOf(".app-header {"), "the first .app-header { is the base rule").toBeLessThan(first);
    // The base rules are the ones before the page-padding block (a nested rule after a `}`
    // would otherwise parse with the same bare selector).
    const flat = parseRules(rules.slice(0, first));
    const page = flat.filter((rule) => rule.selector === ".page");
    expect(page, "the base .page rule exists once").toHaveLength(1);
    expect(declarations(page[0].body)).toEqual([
      ["max-width", "calc(var(--content-max-width) + 2 * var(--padding-page-inline))"],
      ["margin", "0 auto"],
      ["padding-inline", "var(--padding-page-inline)"],
    ]);
    const header = flat.filter((rule) => rule.selector === ".app-header");
    expect(header, "the base .app-header rule exists once").toHaveLength(1);
    expect(declarations(header[0].body)).toEqual([
      ["background", "var(--color-surface)"],
      ["color", "var(--color-text)"],
      ["border-bottom", "var(--border-header-rule) solid var(--color-primary)"],
      ["padding", "var(--padding-header)"],
    ]);
  });

  test("the tokens keep their values and single definitions; the block declares no custom property (NP5)", () => {
    const tokens = rootTokens();
    const expected: Array<[string, string]> = [
      ["--padding-page-inline", "48px"],
      ["--padding-header", "12px 48px"],
      ["--space-3", "12px"],
      ["--space-4", "16px"],
    ];
    for (const [name, value] of expected) {
      expect(
        tokens.filter(([property]) => property === name),
        `${name} is defined once in :root`,
      ).toEqual([[name, value]]);
      expect(count(rules, `${name}:`), `${name} is defined only once in globals.css`).toBe(1);
    }
    const defined = new Set(tokens.map(([property]) => property));
    for (const rule of nestedRules(pagePaddingBlock())) {
      for (const [property, value] of declarations(rule.body)) {
        expect(property.startsWith("--"), `${rule.selector} declares ${property}`).toBe(false);
        for (const part of value.split("var(").slice(1)) {
          const token = part.slice(0, part.indexOf(")"));
          expect(defined.has(token), `${token} is defined in :root`).toBe(true);
        }
      }
    }
  });

  test("only the two base rules and the two NP3 rules set padding on .page or .app-header; no !important (NP6)", () => {
    const targeting = allRules().filter(
      (rule) =>
        rule.selector
          .split(",")
          .map((part) => part.trim())
          .some((part) => hasClassToken(part, ".page") || hasClassToken(part, ".app-header")) &&
        rule.properties.some((property) => property.startsWith("padding")),
    );
    expect(
      targeting.map((rule) => rule.selector),
      "exactly four rules set a padding property on .page or .app-header",
    ).toEqual([".app-header", ".page", ".page", ".app-header"]);
    const first = rules.indexOf(MEDIA_QUERY);
    const blockEnd = first + pagePaddingBlock().length;
    expect(targeting[0].at, "the base .app-header rule").toBeLessThan(first);
    expect(targeting[1].at, "the base .page rule").toBeLessThan(first);
    for (const rule of targeting.slice(2)) {
      expect(rule.at, `${rule.selector} is nested in the page-padding block`).toBeGreaterThan(first);
      expect(rule.at, `${rule.selector} is nested in the page-padding block`).toBeLessThan(blockEnd);
    }
    expect(compact(rules).includes("!important"), "no !important anywhere in globals.css").toBe(false);
  });

  test("the D3a block is the last 480px query, inside the Story 1.19 section, unchanged (NP7)", () => {
    const first = rules.indexOf(MEDIA_QUERY);
    const last = rules.lastIndexOf(MEDIA_QUERY);
    expect(last, "the D3a block comes after the page-padding block").toBeGreaterThan(first);
    expect(last, "the D3a block is inside the Story 1.19 section").toBeGreaterThan(rules.indexOf(".button-secondary {"));
    const block = blockAt(last);
    expect(last + block.length, "the D3a block ends before the Story 1.20 section").toBeLessThan(
      rules.indexOf(".quiz-list {"),
    );
    expect(count(block, "{"), "the D3a block holds exactly one nested rule").toBe(2);
    expect(count(block, "}"), "the D3a block holds exactly one nested rule").toBe(2);
    const nested = nestedRules(block);
    expect(nested.map((rule) => rule.selector)).toEqual([".flashcard"]);
    expect(declarations(nested[0].body)).toEqual([["padding", "var(--space-7) var(--space-4)"]]);
  });

  test("the block has no width/height, raw colour, vw, clamp(), min(), .result-panel, :focus-visible or outline (NP8)", () => {
    const block = pagePaddingBlock();
    for (const rule of nestedRules(block)) {
      for (const [property] of declarations(rule.body)) {
        // The exact property name, so padding-inline is allowed.
        expect(property === "width" || property === "height", `${rule.selector} ${property}`).toBe(false);
      }
    }
    for (const forbidden of ["#", "rgb(", "hsl(", "vw", "clamp(", "min(", ".result-panel", ":focus-visible", "outline"]) {
      expect(block.includes(forbidden), `the block contains ${forbidden}`).toBe(false);
    }
  });

  test("the Story 1.20 section still has no at-rule; the block is outside the Story 1.17–1.20 sections (NP9)", () => {
    const quizAt = rules.indexOf(".quiz-list {");
    expect(quizAt, "the Story 1.20 section exists").toBeGreaterThan(0);
    expect(rules.slice(quizAt).includes("@"), "no at-rule in the Story 1.20 section").toBe(false);
    const blockEnd = rules.indexOf(MEDIA_QUERY) + pagePaddingBlock().length;
    for (const anchor of [".summary-text {", ".key-concepts {", ".button-secondary {", ".quiz-list {"]) {
      expect(blockEnd, `the block lies before the section starting ${anchor}`).toBeLessThan(rules.indexOf(anchor));
    }
  });
});
