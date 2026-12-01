/** The loading indicator (DESIGN.md): decorative, static under reduced motion. */
export default function LoadingIndicator() {
  return (
    <svg
      className="loading-indicator"
      viewBox="0 0 28 28"
      width="28"
      height="28"
      aria-hidden="true"
      focusable="false"
    >
      <circle
        className="loading-indicator__track"
        cx="14"
        cy="14"
        r="11"
        fill="none"
        stroke="currentColor"
        strokeWidth="3"
      />
      <path
        className="loading-indicator__arc"
        d="M14 3a11 11 0 0 1 11 11"
        fill="none"
        stroke="currentColor"
        strokeWidth="3"
        strokeLinecap="round"
      />
    </svg>
  );
}
