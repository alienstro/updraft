# Security

## Report a problem

Please report vulnerabilities in private. Use GitHub private vulnerability reporting on this
repository (the "Security" tab, then "Report a vulnerability"). Do not open a public issue.

## What the project guarantees

- Dry run is the default.
- Live actions need your confirmation first.
- Steps like send, delete and similar pause for your review.
- Pressing Esc twice, or moving the mouse, stops a run.
- Keys are read from the environment at call time and never written to disk.
- There is no telemetry.

## What you should know

In a live run, screenshots and the task go to the model provider you chose.

To limit this:

- Use a local model with `ollama:`.
- Use dry run.
- Close private windows before you start.
