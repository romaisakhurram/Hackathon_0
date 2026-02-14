# Process Inbox Skill

## Description
When the user says "process inbox", this skill will:

1. Read everything in `needs_action/` folder
2. For each file, create a `plan_xxx.md` in `plans/` folder
3. After completing the task, move the file to `done/` folder
4. Update `dashboard.md` with the latest status

## Implementation Steps
1. Scan `needs_action/` for new files
2. For each file, analyze its content and create a plan
3. Save the plan as `plan_xxx.md` in the `plans/` directory
4. Execute the plan if possible
5. Move the original file to `done/` with appropriate metadata
6. Update the dashboard with completion status
7. Log the activity in the logs folder

## Notes
- Ensure all actions are logged for accountability
- Maintain metadata for traceability
- Update dashboard with real-time status