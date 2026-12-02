import { fileKind } from "../lib/file-check";
import { formatFileSizeMb } from "../lib/format";
import ErrorIcon from "./ErrorIcon";
import FileIcon from "./FileIcon";
import LockIcon from "./LockIcon";

/** The id of the problem text; `Last opp` and `Generer` are described by it. */
export const FILE_PROBLEM_ID = "real-file-problem";

/*
 * The chosen file (Story 2.5, D4, D6; UX-DR-15, UX-DR-16): icon, name, type and size, and the
 * problem in text when the pre-check failed. That one visible text is the inline message, the
 * chip's own statement of the problem and the buttons' description.
 *
 * Not interactive and not a live region. The name is a text node, so markup in it is inert;
 * `<bdi>` keeps bidirectional characters in it from reordering the text around it. The type
 * comes from the real extension; an unsupported type is not named. In the locked bar a
 * decorative padlock follows (Story 2.6, D3).
 *
 * After a file rejection in S5 (Story 2.8, D4) the chip is the problem variant and states the
 * problem as visually hidden text, the error headline, without an `id`: the headline itself is
 * visible in the results area.
 */
export default function FileChip({
  name,
  size,
  problem,
  hiddenProblem = null,
  locked = false,
}: {
  name: string;
  size: number;
  problem: string | null;
  hiddenProblem?: string | null;
  locked?: boolean;
}) {
  const kind = fileKind(name);
  const shownSize = `${formatFileSizeMb(size)} MB`;
  const marked = problem !== null || hiddenProblem !== null;
  return (
    <div className={marked ? "file-chip file-chip-problem" : "file-chip"}>
      {marked ? <ErrorIcon className="file-chip__icon" /> : <FileIcon className="file-chip__icon" />}
      <div className="file-chip__text">
        <p className="file-chip__name">
          <bdi>{name}</bdi>
        </p>
        <p className="file-chip__meta">{kind === null ? shownSize : `${kind} · ${shownSize}`}</p>
        {problem !== null && (
          <p id={FILE_PROBLEM_ID} className="file-chip__problem">
            {problem}
          </p>
        )}
        {problem === null && hiddenProblem !== null && <p className="sr-only">{hiddenProblem}</p>}
      </div>
      {locked && <LockIcon className="file-chip__icon" />}
    </div>
  );
}
