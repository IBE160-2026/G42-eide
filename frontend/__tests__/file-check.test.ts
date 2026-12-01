import { describe, expect, test } from "vitest";
import { checkFile, fileKind, fileProblemText } from "../lib/file-check";

const LIMIT = 10_485_760;
const TYPE_TEXT = "Bare PDF- og TXT-filer støttes.";

describe("fileKind: the backend's name rule (FC11)", () => {
  test.each([
    ["a.pdf", "PDF"],
    ["a.PDF", "PDF"],
    ["a.Pdf", "PDF"],
    ["a.txt", "TXT"],
    ["a.b.TxT", "TXT"],
    ["æ.pdf", "PDF"],
    ["a..pdf", "PDF"],
    [" .pdf", "PDF"],
    ["..pdf", "PDF"],
    ["x\u202Efdp.txt", "TXT"],
  ])("%j is %s", (name, kind) => {
    expect(fileKind(name)).toBe(kind);
  });

  test.each([
    ".pdf", ".txt", "pdf", "a.", "a.pdf.", "a.pdf.exe", "a.docx", "a.pdfx", "a.xpdf", "a.pdf ", "a. pdf", "a.pd", "a.txt\n", "",
    "a.ｐｄｆ", "a.PDĐ",
  ])("%j is neither", (name) => {
    expect(fileKind(name)).toBeNull();
  });
});

describe("checkFile and its text (FC12, FC13)", () => {
  test.each([LIMIT, 1, 10_485_759, 2_621_440])("a limit of %i bytes is inclusive and exact", (limit) => {
    expect(checkFile({ name: "a.pdf", size: limit - 1 }, limit)).toBeNull();
    expect(checkFile({ name: "a.pdf", size: limit }, limit)).toBeNull();
    expect(checkFile({ name: "a.pdf", size: limit + 1 }, limit)).toBe("size");
    expect(checkFile({ name: "a.txt", size: limit + 1 }, limit)).toBe("size");
  });

  test("the type comes first; an empty file passes", () => {
    expect(checkFile({ name: "a.docx", size: LIMIT + 1 }, LIMIT)).toBe("type");
    expect(checkFile({ name: "a.docx", size: 1 }, LIMIT)).toBe("type");
    expect(checkFile({ name: "a.txt", size: 0 }, LIMIT)).toBeNull();
  });

  test.each(["", "application/pdf", "text/plain", "image/png", "application/x-evil"])("the MIME type %j is ignored", (type) => {
    expect(checkFile(new File(["x"], "a.pdf", { type }), LIMIT)).toBeNull();
    expect(checkFile(new File(["x"], "a.exe", { type }), LIMIT)).toBe("type");
  });

  test("the approved texts, with the limit from status", () => {
    expect(fileProblemText({ name: "a.exe", size: 1 }, LIMIT)).toBe(TYPE_TEXT);
    expect(fileProblemText({ name: "a.exe", size: LIMIT + 1 }, LIMIT)).toBe(TYPE_TEXT);
    const size = (limit: number) => fileProblemText({ name: "a.pdf", size: limit + 1 }, limit);
    expect(size(LIMIT)).toBe("Filen er større enn 10 MB. Velg en mindre fil.");
    expect(size(2_621_440)).toBe("Filen er større enn 2,5 MB. Velg en mindre fil.");
    expect(size(10_485_759)).toBe("Filen er større enn 9,9 MB. Velg en mindre fil.");
    expect(fileProblemText({ name: "a.pdf", size: LIMIT }, LIMIT)).toBeNull();
  });
});
