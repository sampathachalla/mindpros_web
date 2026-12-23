# Goal Planner execution files

- `Plans/`: request JSON for `achieve` (use `plan_only: true` first for complex graphs).
- `Recipes/`: reusable product definitions (engine + code/calls + outputs).
- `Manifests/`: persistent build manifests (what was built, from which definition hash). The planner's own cache dies with the MCP connection.
- `Receipts/`: saved receipts (paths and SHA-256) from runs.
- `Validation/`: checks on produced outputs.
Session outputs go to `10_Cache/Goal_Planner` (disposable). CLI client: `production/tools/gp_client.py`.
