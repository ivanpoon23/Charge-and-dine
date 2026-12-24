/** 111 becomes "1 hr 51 min", and 45 becomes "45 min" */
export function formatMinutes(minutes: number) {
  const total = Math.round(minutes);
  const hours = Math.floor(total / 60);
  return hours > 0 ? `${hours} hr ${total % 60} min` : `${total} min`;
}
