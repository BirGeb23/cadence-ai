# Cadence

**Write in your own voice.** Cadence learns the rhythm of how you write, then drafts your emails and messages so they sound like *you* — not like generic AI.

**Why I built it.** I kept reaching for AI to draft emails and then rewriting almost every line, because the output never sounded like me. So I flipped it around: Cadence learns my actual voice first, which means the draft comes back sounding like something I'd write — and I actually save the time instead of spending it on cleanup.

> Built for the AWS "Build a Productivity App" Weekend Challenge, running on AWS Free Tier: Amazon Bedrock + AWS Lambda + AWS Amplify.

**Live demo:** https://staging.d35qwhkzb8tnew.amplifyapp.com

---

## What it does

Most "AI email writers" produce text that reads like a template. Cadence starts the other way around: you paste a few things you've actually written, and it builds a short profile of your voice — your tone, your greetings and sign-offs, your sentence rhythm. Every draft is then generated against those real samples, so the output sounds like you wrote it.

The loop is three steps:

1. **Voice** — paste 1–3 of your own past messages. Cadence reflects back what it heard (tone words + concrete habits) so you can see it "got" you.
2. **Brief** — give it the gist of what you need to say, the channel (email / Slack / text), and a length.
3. **Draft** — it writes the message in your voice. Refine with one tap (shorter, warmer, more direct…) or tell it exactly what to change, then copy.

## How it works

```
Browser (Amplify Hosting, static index.html)
        │  POST { system, messages }
        ▼
AWS Lambda  (Python, Function URL, CORS)
        │  Converse API
        ▼
Amazon Bedrock — Nova Lite   (us-east-1, on-demand)
```

- **Front end** is a single static `index.html` (React via CDN) hosted on **AWS Amplify**. No build step.
- **Backend** is one **AWS Lambda** with a public **Function URL**. It takes the prompt, calls **Amazon Bedrock** with the **Nova Lite** model through the Converse API, and returns the text. Keeping the model call server-side means no AWS credentials ever touch the browser.
- Nothing is stored — your samples live in memory and clear on reload.

## Built with

- **Amazon Bedrock** (Nova Lite) — the model doing the drafting
- **AWS Lambda** — serverless glue, no servers to manage
- **AWS Amplify Hosting** — static front-end hosting
- React 18 (CDN) · Python 3.13

## Run it yourself

**1. Enable the model.** In the Bedrock console (region **us-east-1**), open *Model access* and enable **Amazon Nova Lite**.

**2. Create the Lambda.** New function, runtime **Python 3.13**, paste [`lambda/lambda_function.py`](lambda/lambda_function.py), Deploy. Then:
   - Set the **timeout to 30s** (default 3s is too short for model calls).
   - Add an inline IAM policy to the function's role granting `bedrock:InvokeModel`:
     ```json
     { "Version": "2012-10-17",
       "Statement": [{ "Effect": "Allow", "Action": ["bedrock:InvokeModel"], "Resource": "*" }] }
     ```
   - Create a **Function URL** (Auth type: NONE) with CORS: allow origin `*`, headers `content-type`, methods `POST`. Copy the URL.
   - **Grant public invoke access.** Function URLs created after **October 2025** need **two** resource-based permissions, not one — `lambda:InvokeFunctionUrl` *and* `lambda:InvokeFunction` (the latter scoped with `--invoked-via-function-url`). With only the first, the URL returns **`403 Forbidden`** even though the config looks correct. Add both:
     ```bash
     # 1) allow the public URL itself
     aws lambda add-permission --function-name cadence-draft \
       --statement-id FunctionURLAllowPublicAccess \
       --action lambda:InvokeFunctionUrl \
       --principal "*" \
       --function-url-auth-type NONE \
       --region us-east-1

     # 2) allow the underlying function invoke *via* that URL (the post-Oct-2025 requirement)
     aws lambda add-permission --function-name cadence-draft \
       --statement-id UrlPolicyInvokeFunction \
       --action lambda:InvokeFunction \
       --principal "*" \
       --invoked-via-function-url \
       --region us-east-1
     ```

**3. Wire the front end.** In [`web/index.html`](web/index.html), paste your Function URL into the `FUNCTION_URL` constant near the top.

**4. Deploy.** Zip `web/index.html` (file at the zip root) and drag it into **AWS Amplify → Deploy without Git**. You'll get a live URL.

## Notes

- The Function URL is public (Auth NONE) so the browser can reach it — fine for a demo; delete it or add throttling afterward.
- Everything stays in **us-east-1** (Lambda + Bedrock in the same region).

## License

MIT — see [LICENSE](LICENSE).
