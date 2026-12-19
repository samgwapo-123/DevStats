import { Fragment, useEffect, useState } from "react";
import { createPortal } from "react-dom";
import type { Contributions, PublicCalendar, PublicSummary } from "@/lib/api";
import { contributionTooltip } from "@/lib/contributions";

const monthName = new Intl.DateTimeFormat("en", { month: "short", timeZone: "UTC" });
const heatClasses = ["heat-0", "heat-1", "heat-2", "heat-3", "heat-4"];
const tooltipId = "contribution-tooltip";

type ActivityData = {
  summary: Pick<PublicSummary, "activity">;
  contributions: PublicCalendar | Contributions | null;
};

type HeatTooltip = {
  day: string;
  label: string;
  left: number;
  top: number;
  placement: "top" | "bottom";
};

export default function Activity({ data }: { data: ActivityData }) {
  const [detail, setDetail] = useState("");
  const [tooltip, setTooltip] = useState<HeatTooltip | null>(null);
  const calendar = data.contributions;
  const { active, recent, stale } = data.summary.activity;
  const days = calendar?.days ?? [];
  const offset = days.length ? new Date(days[0].day).getUTCDay() : 0;
  const months = Object.entries(calendar?.monthly ?? {});
  const peak = Math.max(1, ...months.map(([, count]) => count));
  const sum = days.reduce((total, day) => total + day.count, 0);
  const maxDay = Math.max(1, ...days.map(day => day.count));

  useEffect(() => {
    if (!tooltip) return;
    const hide = () => setTooltip(null);
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") hide();
    };
    window.addEventListener("scroll", hide, true);
    window.addEventListener("resize", hide);
    window.addEventListener("keydown", onKeyDown);
    return () => {
      window.removeEventListener("scroll", hide, true);
      window.removeEventListener("resize", hide);
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [tooltip]);

  function showTooltip(day: string, label: string, target: HTMLElement) {
    const rect = target.getBoundingClientRect();
    const placement = rect.top > 72 ? "top" : "bottom";
    const halfWidth = Math.max(0, Math.min(140, window.innerWidth / 2 - 12));
    const left = Math.min(Math.max(rect.left + rect.width / 2, halfWidth + 12), window.innerWidth - halfWidth - 12);
    setTooltip({
      day,
      label,
      left,
      top: placement === "top" ? rect.top - 8 : rect.bottom + 8,
      placement,
    });
    setDetail(label);
  }

  function hideTooltip(day: string) {
    setTooltip(current => current?.day === day ? null : current);
  }

  return (
    <section className="panel activity-panel" aria-label="Activity">
      {calendar && days.length ? (
        <>
          <div className="chart-heading">
            <h2>{sum.toLocaleString()} contributions in {days.length} days</h2>
            <small>{days[0].day} – {days[days.length - 1].day}</small>
          </div>
          {sum !== calendar.total && (
            <p className="chart-note">GitHub reports {calendar.total} overall. Both charts use the daily counts shown here.</p>
          )}
          <div className="chart-scroll" tabIndex={0} aria-label="Daily contributions">
            <div className="heatmap">
              {days.map(({ day, count }, index) => {
                const column = Math.floor((index + offset) / 7) + 1;
                const row = (index + offset) % 7 + 2;
                const label = contributionTooltip(count, day);
                const shade = Math.ceil(4 * Math.sqrt(count / maxDay));
                return (
                  <Fragment key={day}>
                    <button
                      type="button"
                      aria-label={label}
                      aria-describedby={tooltip?.day === day ? tooltipId : undefined}
                      className={"heat-cell " + heatClasses[shade]}
                      onPointerEnter={event => showTooltip(day, label, event.currentTarget)}
                      onPointerLeave={() => hideTooltip(day)}
                      onFocus={event => showTooltip(day, label, event.currentTarget)}
                      onBlur={() => hideTooltip(day)}
                      onClick={event => showTooltip(day, label, event.currentTarget)}
                      style={{ gridColumn: column, gridRow: row }}
                    />
                    {day.endsWith("-01") && index < days.length - 12 && (
                      <span style={{ gridColumn: column }}>{monthName.format(new Date(day))}</span>
                    )}
                  </Fragment>
                );
              })}
            </div>
          </div>
          <div className="chart-heading">
            <small>{detail || "Hover or select a day to see its count"}</small>
            <small className="legend">Less {heatClasses.map(heat =>
              <i key={heat} className={heat} />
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
      ) : <p role="status" className="empty-note">Contribution data is unavailable. Try refreshing later.</p>}
      <h3>Repository activity</h3>
      <div className="activity-counts">
        <span><strong>{active} active</strong> Last 30 days</span>
        <span><strong>{recent} recent</strong> 31–183 days ago</span>
        <span><strong>{stale} stale</strong> Older or no pushes</span>
      </div>
      <small>Based on the last push to each non-fork repository.</small>
      {tooltip && createPortal(
        <div
          id={tooltipId}
          role="tooltip"
          className="heat-tooltip"
          data-placement={tooltip.placement}
          style={{ left: tooltip.left, top: tooltip.top }}
        >
          {tooltip.label}
        </div>,
        document.body,
      )}
    </section>
  );
}
