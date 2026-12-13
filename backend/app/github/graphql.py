"""The authenticated viewer is always determined by the server-side token."""

CONTRIBUTIONS = """
query DashboardContributions {
  viewer {
    contributionsCollection {
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date contributionCount }
        }
      }
    }
  }
}
"""
