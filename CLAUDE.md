# Cadence — project context

Working notes for anyone (including Claude) picking this up in a new session.
For the public-facing overview, see `README.md`; this file adds the *why* and the *what's-left*.

## What this is

**Cadence** is a personal AI drafting tool: paste a few things you've written, it learns
your voice, then drafts emails/messages that sound like you. Built for the **AWS "Build a
Productivity App" Weekend Challenge** (runs July 10–13, 2026). Goal: a qualifying submission —
a personal AI productivity tool deployed on AWS Free Tier — to earn an AWS Builder Jacket
(first 50 qualifying submissions win).

One-line pitch: *"Cadence learns the rhythm of how you write, then drafts as you."*

## Architecture

```
Browser (static index.html, React via CDN)  →  Lambda (Function URL, CORS)  →  Bedrock Nova Lite (Converse)
```

- `web/index.html` — single-file front end, no build step. Hosted on **AWS Amplify** (manual
  drag-and-drop deploy). Talks to the backend via one `FUNCTION_URL` constant near the top.
- `lambda/lambda_function.py` — Python Lambda. Receives `{system, messages}`, calls Bedrock,
  returns `{text}`. Model call stays server-side so no AWS creds hit the browser.
- Three front-end actions all hit the same Lambda: **learn voice** (returns JSON profile),
  **draft**, **refine**.

## Decisions locked in

- **Name:** Cadence. Repo `cadence-ai`. (Runner-up names were Understudy / Timbre / Inkling —
  Cadence chosen despite being a touch abstract; the tagline carries the meaning.)
- **Model:** Amazon **Nova Lite** (`amazon.nova-lite-v1:0`) — cheap, fast, on-demand in us-east-1.
- **Region:** **us-east-1** for everything (Lambda + Bedrock same region).
- **Deploy path:** AWS Console, by hand (fastest to a live URL; no CLI/IaC).
- **Front end:** React via CDN + Babel standalone, so it's one static file with no build tooling.

## Gotchas (things that will bite you)

- **Lambda timeout must be 30s.** Default is 3s and model calls exceed it → drafts "time out."
- **IAM:** the Lambda role needs `bedrock:InvokeModel` (inline policy, Resource `*` is fine here).
- **Function URL** is Auth type **NONE** (public) + CORS (origin `*`, headers `content-type`,
  methods `POST`). Needed so the browser can call it directly. Delete/throttle after the challenge.
- **RESOLVED — Function URL needs TWO permissions (post-Oct-2025).** A public Function URL returned
  `403 Forbidden` to every request despite a correct auth-NONE config and a `lambda:InvokeFunctionUrl`
  statement. Function URLs created after **October 2025** also require a second resource-based
  permission, `lambda:InvokeFunction` scoped with `--invoked-via-function-url`. Fix:
  `aws lambda add-permission --function-name cadence-draft --statement-id UrlPolicyInvokeFunction --action lambda:InvokeFunction --principal "*" --invoked-via-function-url --region us-east-1`.
  (Not a new-account activation hold, which was the initial wrong guess — it was purely the missing permission.)
- **Model access** must be enabled in the Bedrock console first (Model access → Amazon Nova Lite).
- If Bedrock errors with *"on-demand throughput isn't supported… use an inference profile"*,
  switch `MODEL_ID` in the Lambda to `us.amazon.nova-lite-v1:0` and redeploy.
- Front-end text uses real Unicode chars (—, …, ✓). Do **not** write them as `\uXXXX` escapes in
  JSX text/attributes — they render literally. (This was a bug we already fixed once.)

## Status / next steps

- [x] Enable Nova Lite model access in Bedrock (us-east-1) — auto-provisioned on first invoke
- [x] Create Lambda, set 30s timeout, add IAM policy, create Function URL
- [x] Grant both Function URL permissions (`InvokeFunctionUrl` + `InvokeFunction`) — see gotcha above
- [x] Paste Function URL into `web/index.html`
- [x] Deploy `web/index.html` on Amplify → **live at https://staging.d35qwhkzb8tnew.amplifyapp.com**
- [x] Put the live Amplify URL into `README.md`
- [x] Add a personal "why I built it" line to the README
- [ ] Submit per the challenge Terms (Builder Center post with live URL + write-up — confirm exact steps)

## Conventions

- Keep the front end a single static file (no build step) unless there's a strong reason to add one.
- Commit in small, meaningful chunks with present-tense messages (e.g. "Add refine-by-tone chips").
