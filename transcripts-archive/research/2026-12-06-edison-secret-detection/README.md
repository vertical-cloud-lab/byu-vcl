# Edison literature review: secret and PII detection for transcript redaction (2026-12-06)

Edison Scientific `LITERATURE_HIGH` task (id in `_task_id.json`). The question is in `query.md`, the answer in
`answer.md` (about 30 papers, including SecretBench / Basak et al. ESEM 2023, Meli et al. NDSS 2019, Zhou et al.
IEEE S&P 2025, and Presidio/NER benchmarks), and the full trajectory in `task_full.json`.

What `transcripts.py` and `REVIEW.md` took from it:

- New detectors: webhook URLs (Slack, Discord, Teams), Telegram bot tokens, signed URLs (S3, GCS, Azure SAS),
  JDBC URLs with passwords, Stripe/SendGrid/Twilio/Mailgun/Google-refresh/Grafana/Shopify/Linear keys, Azure
  `AccountKey=`, and share links for Google Docs/Sheets/Drive/Forms, ChatGPT, Claude, Box, Dropbox and Microsoft
  Forms.
- Hex secrets only next to a credential word, because commit SHAs and digests are everywhere (alphabet-specific
  thresholds, Ruzbahani 2026).
- Base64-wrapped secrets: long base64 runs are decoded and checked for known token formats.
- International phone numbers written with a `+` country code.
- An allowlist of documentation placeholders (`AKIAIOSFODNN7EXAMPLE`, `sk_live_111…`, `<your-token>`).
- Few-shot examples of real misses in `REVIEW.md`, which improved LLM precision and recall in the cited
  evaluations.

Not adopted yet: Presidio/spaCy NER for names (about 0.95 PERSON recall, but a large dependency; the Claude review
covers names), and live or checksum verification of keys (we redact candidates regardless of whether they're live).
