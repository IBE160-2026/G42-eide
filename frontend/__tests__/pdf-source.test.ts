import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import { createPdfUrl, demoPdfSource } from "../lib/pdf-source";

/* Story 2.7: the PDF source of real mode (rows OP4, OP5, OP20). Dummy files only. */

let made: Blob[];

beforeEach(() => {
  made = [];
  vi.spyOn(URL, "createObjectURL").mockImplementation((object) => {
    made.push(object as Blob);
    return `blob:test/${made.length}`;
  });
});

afterEach(() => {
  vi.restoreAllMocks();
});

describe("createPdfUrl", () => {
  test.each(["", "application/pdf", "text/html", "text/plain", "image/svg+xml", "application/x-pdf", "x"])("a file with the type %j becomes application/pdf (OP5)", async (type) => {
    const bytes = new Uint8Array([37, 80, 68, 70, 0, 255, 13, 10]);
    const file = new File([bytes], "a.pdf", { type });
    expect(createPdfUrl(file)).toBe("blob:test/1");
    expect(made).toHaveLength(1);
    expect(made[0]).not.toBe(file);
    expect(made[0]).not.toBeInstanceOf(File);
    expect([made[0].type, made[0].size]).toEqual(["application/pdf", 8]);
    expect([...new Uint8Array(await made[0].arrayBuffer())]).toEqual([...bytes]);
  });

  test.each(["a.pdf", "B.PDF", "a.b.pdf", "æøå 漢 😀.pdf", "x‮fdp.pdf", "a.txt.pdf"])("%j is a PDF (OP5)", (name) => {
    expect(createPdfUrl(new File(["x"], name))).toBe("blob:test/1");
  });

  test.each(["a.txt", "A.TXT", "a.pdf.txt", ".pdf", "pdf", "a.docx", "a.html", "a.pdfx", ""])("%j gives no URL, whatever its type (OP20)", (name) => {
    expect(createPdfUrl(new File(["x"], name, { type: "application/pdf" }))).toBeNull();
    expect(made).toHaveLength(0);
  });

  test("an exception gives no URL (OP20)", () => {
    vi.mocked(URL.createObjectURL).mockImplementation(() => {
      throw new Error("no");
    });
    expect(createPdfUrl(new File(["x"], "a.pdf"))).toBeNull();
  });

  test("two calls give two URLs; the demo source makes none", () => {
    const file = new File(["x"], "a.pdf");
    expect([createPdfUrl(file), createPdfUrl(file)]).toEqual(["blob:test/1", "blob:test/2"]);
    vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
    expect(demoPdfSource()).toBe("http://127.0.0.1:8000/api/demo/sample.pdf");
    vi.unstubAllEnvs();
    expect(made).toHaveLength(2);
  });
});
