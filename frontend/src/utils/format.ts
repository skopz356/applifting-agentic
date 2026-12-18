export function formatTime(timestamp: number | null): string {
  if (timestamp === null) return "--:--";
  return new Date(timestamp * 1000).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatVisibility(visibilityMeters: number | null): string {
  if (visibilityMeters === null) return "N/A";
  return `${(visibilityMeters / 1_000).toFixed(1)} km`;
}
