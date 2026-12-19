const MONTHS = [
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December",
];

function ordinal(day: number) {
  const remainder = day % 100;
  if (remainder >= 11 && remainder <= 13) return `${day}th`;
  switch (day % 10) {
    case 1:
      return `${day}st`;
    case 2:
      return `${day}nd`;
    case 3:
      return `${day}rd`;
    default:
      return `${day}th`;
  }
}

export function contributionDate(day: string) {
  const [, month, date] = day.split("-").map(Number);
  return `${MONTHS[month - 1]} ${ordinal(date)}`;
}

export function contributionTooltip(count: number, day: string) {
  const date = contributionDate(day);
  if (count === 0) return `No contributions on ${date}.`;
  const amount = count.toLocaleString("en-US");
  return `${amount} ${count === 1 ? "contribution" : "contributions"} on ${date}.`;
}
