import type { ValidatedSummary } from "../lib/contracts";
import PageLinks from "./PageLinks";

/*
 * The Sammendrag panel content (Story 1.17, D1, D2; AR-19, AD-18, UX-DR-23).
 *
 * - The summary text is one plain React text node in `p.summary-text`: nothing in it is
 *   interpreted as HTML or Markdown. Line breaks are preserved by CSS (`white-space:
 *   pre-line`), not by markup.
 * - The page links follow as a separate block, a sibling of the paragraph (never inside it).
 *   `PageLinks` renders nothing for a summary without pages or without a PDF source.
 *
 * `textLang` marks the text's language, never the links' (Story 2.6, D8).
 *
 * Returns a Fragment, so both sit directly in the panel after its heading.
 */
export default function SummaryContent({
  summary,
  pdfSource,
  textLang,
}: {
  summary: ValidatedSummary;
  pdfSource: string | null;
  textLang?: "en";
}) {
  return (
    <>
      <p className="summary-text" lang={textLang}>{summary.text}</p>
      <PageLinks pages={summary.pages} pdfSource={pdfSource} />
    </>
  );
}
