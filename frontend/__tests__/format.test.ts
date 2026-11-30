import { describe, expect, test } from "vitest";
import { formatUploadLimitMb } from "../lib/format";

const MB = 1_048_576;

describe("formatUploadLimitMb (Story 2.4, RS7)", () => {
  test.each([
    [10_485_760, "10"],
    [10_485_759, "9,9"],
    [10_485_761, "10"],
    [2_516_583, "2,4"],
    [2_516_582, "2,3"],
    [1_572_864, "1,5"],
    [1_048_576, "1"],
    [104_858, "0,1"],
    [104_857, "0"],
    [1, "0"],
    [1_073_741_824, "1024"],
  ])("%i bytes is %s", (bytes, shown) => {
    expect(formatUploadLimitMb(bytes)).toBe(shown);
  });

  test("never overstates the limit, and is less than 0.1 MB below it, up to 20 MB", () => {
    for (let tenth = 0; tenth <= 200; tenth++) {
      const exact = (tenth * MB) / 10;
      for (const bytes of [Math.floor(exact) - 1, Math.floor(exact), Math.ceil(exact), Math.ceil(exact) + 1]) {
        if (bytes < 1) continue;
        const shown = formatUploadLimitMb(bytes);
        expect(shown).toMatch(/^[0-9]+(,[1-9])?$/);
        const tenths = Math.round(Number(shown.replace(",", ".")) * 10);
        // Compared in whole numbers: shown MB × 1,048,576 ≤ bytes < (shown + 0.1) MB × 1,048,576.
        expect(tenths * MB <= bytes * 10, `${bytes} shown as ${shown}`).toBe(true);
        expect((tenths + 1) * MB > bytes * 10, `${bytes} shown as ${shown}`).toBe(true);
      }
    }
  });
});
