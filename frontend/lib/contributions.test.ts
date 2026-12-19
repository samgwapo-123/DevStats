import assert from "node:assert/strict";
import test from "node:test";

import { contributionDate, contributionTooltip } from "./contributions.ts";

test("formats the GitHub-style tooltip example", () => {
  assert.equal(contributionTooltip(12, "2026-12-15"), "12 contributions on December 15th.");
});

test("uses singular wording for one contribution", () => {
  assert.equal(contributionTooltip(1, "2026-12-01"), "1 contribution on December 1st.");
});

test("uses zero wording for days without contributions", () => {
  assert.equal(contributionTooltip(0, "2026-09-22"), "No contributions on September 22nd.");
});

test("uses ordinal suffixes correctly across month boundaries", () => {
  const cases = [
    ["2026-01-01", "January 1st"],
    ["2026-02-02", "February 2nd"],
    ["2026-03-03", "March 3rd"],
    ["2026-04-04", "April 4th"],
    ["2026-05-11", "May 11th"],
    ["2026-06-12", "June 12th"],
    ["2026-07-13", "July 13th"],
    ["2026-08-21", "August 21st"],
    ["2026-09-22", "September 22nd"],
    ["2026-10-23", "October 23rd"],
    ["2026-11-30", "November 30th"],
    ["2026-12-31", "December 31st"],
  ];

  for (const [day, expected] of cases) {
    assert.equal(contributionDate(day), expected);
  }
});

test("formats large counts with thousands separators", () => {
  assert.equal(contributionTooltip(1234, "2026-12-15"), "1,234 contributions on December 15th.");
});
