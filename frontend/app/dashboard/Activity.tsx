import { Fragment, useState } from "react";
import type { Contributions, PublicCalendar, PublicSummary } from "@/lib/api";

const monthName = new Intl.DateTimeFormat("en", { month: "short", timeZone: "UTC" });
const colors = ["#e7eeef", "#b7e4d6", "#69c6ab", "#218972", "#084e47"];

type ActivityData = {
  summary: Pick<PublicSummary, "activity">;
  contributions: PublicCalendar | Contributions | null;
};

export default function Activity({ data }: { data: ActivityData }) {
  const [detail, setDetail] = useState("");
  const calendar = data.contributions;
  const { active, recent, stale } = data.summary.activity;
  const days = calendar?.days ?? [];
  const offset = days.length ? new Date(days[0].day).getUTCDay() : 0;
  const months = Object.entries(calendar?.monthly ?? {});
  const peak = Math.max(1, ...months.map(([, count]) => count));
  const sum = days.reduce((total, day) => total + day.count, 0);
  const maxDay = Math.max(1, ...days.map(day => day.count));

  return (
    <section className="panel activity-panel" aria-label="Activity">
      {calendar && days.length ? (
        <>
          <div className="chart-heading">
            <h2>{sum.toLocaleString()} contributions in {days.length} days</h2>
            <small>{days[0].day} – {days[days.length - 1].day}</small>
          </div>
          {sum !== calendar.total && (
            <p>GitHub reports {calendar.total} overall. Both charts use the daily counts shown here.</p>
          )}
          <div className="chart-scroll" tabIndex={0} aria-label="Daily contributions">
            <div className="heatmap">
              {days.map(({ day, count }, index) => {
                const column = Math.floor((index + offset) / 7) + 1;
                const row = (index + offset) % 7 + 2;
                const label = day + " · " + count + (count === 1 ? " contribution" : " contributions");
                const shade = Math.ceil(4 * Math.sqrt(count / maxDay));
                return (
                  <Fragment key={day}>
                    <div role="img" aria-label={label} title={label}
                    onPointerEnter={() => setDetail(label)} onClick={() => setDetail(label)}
                    style={{ gridColumn: column, gridRow: row, background: colors[shade] }} />
                    {day.endsWith("-01") && index < days.length - 12 && (
                      <span style={{ gridColumn: column }}>{monthName.format(new Date(day))}</span>
                    )}
                  </Fragment>
                );
              })}
            </div>
          </div>
          <div className="chart-heading">
            <small>{detail || "Select a day to see its count"}</small>
            <small className="legend">Less {colors.map(color =>
              <i key={color} style={{ background: color }} />
            )} More</small>
          </div>
          <h3>Monthly contributions</h3>
          <div className="chart-scroll" tabIndex={0} aria-label="Monthly contributions">
            <div className="monthly">
              {months.map(([month, count]) => (
                <div key={month} title={month} aria-label={month + " · " + count}>
                  <strong>{count}</strong>
                  <i style={{ height: 92 * count / peak }} />
                  <span>{monthName.format(new Date(month + "-01"))} ’{month.slice(2, 4)}</span>
                </div>
              ))}
            </div>
          </div>
          <small>
            {"restricted" in calendar && <>GitHub reports {calendar.restricted} restricted contributions. </>}
            First and last months may be partial.
          </small>
        </>
      ) : <p role="status">Contribution data is unavailable. Try refreshing later.</p>}
      <h3>Repository activity</h3>
      <div className="activity-counts">
        <span><strong>{active} active</strong> Last 30 days</span>
        <span><strong>{recent} recent</strong> 31–183 days ago</span>
        <span><strong>{stale} stale</strong> Older or no pushes</span>
      </div>
      <small>Based on the last push to each non-fork repository.</small>
    </section>
  );
}
