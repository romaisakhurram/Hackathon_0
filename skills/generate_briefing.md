# Generate Briefing Skill

## Description
When triggered, this skill will:

1. Summarize the last 7 days of activity from `done/` folder
2. Generate plausible revenue numbers for demo purposes
3. Write a beautiful briefing document in `briefings/` folder with tables
4. Update `dashboard.md` with the latest briefing information

## Implementation Steps
1. Scan `done/` folder for files from the last 7 days
2. Extract key information and metrics from completed tasks
3. Calculate revenue based on completed tasks
4. Format the briefing in a professional layout with tables
5. Save the briefing to `briefings/` with today's date
6. Update `dashboard.md` with reference to the new briefing
7. Log the briefing generation activity

## Briefing Sections
- Executive Summary
- Weekly Accomplishments
- Financial Summary
- Upcoming Priorities
- Recommendations

## Notes
- Use consistent formatting for all briefings
- Include revenue projections and actuals
- Reference specific completed tasks
- Maintain professional tone and appearance