Question: We publish redacted transcripts of LLM coding-agent sessions (Claude Code running in GitHub Actions)
as public open datasets. Each transcript is JSON Lines: prompts, model replies, tool calls (shell commands,
file reads) and clipped tool outputs. Before publishing we (1) redact by regular expression, (2) have an LLM
review the redacted text for anything missed, and (3) re-scan. Our current pattern pass covers: service tokens in
their documented formats (GitHub ghp_/ghs_/github_pat_, Anthropic sk-ant-, OpenAI, AWS AKIA/ASIA, Slack xox*,
Hugging Face hf_, Google AIza/ya29., npm, PyPI), PEM private key blocks and OpenSSH key bodies, credentials in
URLs, key=value credential assignments, JWTs, bearer tokens, e-mail addresses, IPv4 addresses, US phone numbers,
Tailscale tailnet names, OneDrive share links, and a Shannon-entropy rule for long random strings (>=24 chars, three
character classes, >=3 digits, entropy >=4.3 bits/char). Real misses so far: an SSH private key whose lines were
split and space-joined inside an environment-variable listing (no BEGIN line), Google Drive/Sheets and ChatGPT share
links, a tailnet hostname list, and individual people's phone numbers.

What does the literature and established practice (tools such as gitleaks, TruffleHog, Yelp detect-secrets, GitHub
secret scanning, GitGuardian, Microsoft Presidio, spaCy/transformer NER for PII, and benchmark studies such as
SecretBench or evaluations of secret-detection precision/recall) recommend to improve recall without flooding false
positives? Specifically:
1. Which detector families and specific patterns are we missing (cloud providers, database URIs, OAuth client
   secrets, webhook URLs, signed URLs with query-string signatures, SSH/PGP material, password-manager exports,
   share links for Google/Box/Dropbox/Notion, API keys with checksums, etc.), with exact regexes where published.
2. Best practice for entropy thresholds per alphabet (hex vs base64 vs base62), and keyword/context gating.
3. Handling secrets split across lines, JSON-escaped text, URL-encoded or base64-wrapped secrets.
4. PII detection for names, phone numbers (international), postal addresses and student/education records in
   free text and logs: what works (Presidio recognizers, NER models) and their measured precision/recall.
5. Verification approaches (checksum validation, live-key validation) and allowlists that cut false positives.
6. Any published work on redacting LLM agent traces or chat logs before public release, and on using an LLM as a
   second-pass reviewer for leaked secrets or PII, including measured performance.
Please give concrete, citable recommendations and patterns we can implement in Python.

# Improving Recall of Secret and PII Redaction in LLM Agent Transcripts: Evidence-Based Recommendations

## 1. Missing Detector Families and Specific Patterns

### 1.1 Benchmark Landscape and Current Tool Performance

The SecretBench dataset—97,479 candidate secrets (15,084 true) from 818 GitHub repositories spanning 49 languages and 311 file types—provides the most comprehensive public evaluation surface (basak2023acomparativestudy pages 2-3, basak2023acomparativestudy pages 1-2). No single tool achieves both high precision and high recall on it; the literature uniformly recommends combining multiple detection layers (basak2023acomparativestudy pages 6-7, basak2023acomparativestudy pages 1-2).

| Tool | Precision | Recall | F1-Score | Benchmark | Key Notes |
|---|---:|---:|---:|---|---|
| Gitleaks | 46% | 88% | 0.60 | SecretBench | Highest recall among the conventional scanners evaluated; generic regexes and entropy checks generated substantial false positives. (basak2023acomparativestudy pages 9-10, basak2023acomparativestudy pages 5-6) |
| TruffleHog | 6%; 90% with `--only-verified` | 52% | 0.11 | SecretBench | Live verification greatly improved precision but reduced findings and can miss active keys when provider endpoints are unavailable. (basak2023acomparativestudy pages 9-10, basak2023acomparativestudy pages 6-7) |
| GitHub Secret Scanner | 75% | 6% | 0.48 reported | SecretBench | Highest conventional-scanner precision, but low recall. The reported F1 is mathematically inconsistent with the stated aggregate precision and recall, so consult the original study before reuse. (basak2023acomparativestudy pages 6-7, basak2023acomparativestudy pages 1-2) |
| SpectralOps | 1% | 67% | Not reported | SecretBench | High recall accompanied by extremely low precision. (basak2023acomparativestudy pages 9-10, basak2023acomparativestudy pages 6-7) |
| Ggshield | 73.36% | 14.86% | Not reported | Cross-platform benchmark | Conservative detector with relatively high precision but low recall. (zhou2025heyyoursecrets pages 8-9) |
| KEYSENTINEL | 91.18% | 81.71% | 0.86 | Cross-platform benchmark: GitHub, PyPI, and WeChat | Combined semantic analysis, machine learning, prefix matching, and layered filtering. (zhou2025heyyoursecrets pages 2-3, zhou2025heyyoursecrets pages 8-9) |
| Secretron | Not reported | Not reported | 0.9874 | SecretBench | Transformer classifier using StringGroup context extraction; result is not directly comparable to repository scanners without checking split and leakage controls. (huang2026checkedinsecretdetection pages 18-20) |
| Fine-tuned LLaMA-3.1 8B | ≈99.7% | ≈97.5% | 0.985 | SecretBench-derived balanced candidate set | Regex candidate extraction followed by contextual classification; estimates derive from 1,463/1,500 secret TPs and 4 FPs. (rahman2025secretbreachdetection pages 7-9, rahman2025secretbreachdetection pages 1-2) |
| GPT-4o, zero-shot | 59.25% | 90.67% | 71.66% | GitHub issue-report candidates | High recall but many false positives without examples or fine-tuning. (ahmed2026secretleakdetection pages 7-8) |
| GPT-4o, few-shot | 70.47% | 92.86% | 80.13% | GitHub issue-report candidates | Few-shot examples improved both precision and recall over zero-shot prompting. (ahmed2026secretleakdetection pages 7-8) |
| GPT, generative evaluation | 49% | 95% | 65% | Hardcoded-secret benchmark | Strong recall but substantial over-flagging; contextual prompting reduced some false positives. (soltaniani2026learningtodetect pages 15-18) |


*Table: Reported benchmark results illustrate the strong precision–recall trade-off among conventional scanners and contextual language-model classifiers. Results are not strictly comparable because datasets, candidate-generation procedures, verification settings, and evaluation units differ.*

### 1.2 Published Regexes for Missing Secret Types

Meli et al. (2019) published validated regexes for eleven high-impact platforms. The following patterns, adapted from their study, cover several categories not in the user's current ruleset (meli2019howbadcan pages 15-15):

- **Amazon MWS Auth Token**: paired with AWS Client ID `AKIA[0-9A-Z]{16}`
- **Google OAuth secret**: `[0-9a-zA-Z\-_]{24}` (context-gated by proximity to OAuth keywords)
- **Google OAuth authorization code**: `4/[0-9A-Za-z\-_]+`
- **Google OAuth refresh token**: `1/[0-9A-Za-z\-_]{43}` or `1/[0-9A-Za-z\-_]{64}`
- **Twilio API secret**: `[0-9a-zA-Z]{32}` (context-gated by Twilio SID proximity)
- **Twitter access token secret**: `[0-9a-zA-Z]{45}`
- **Stripe API key** (already covered but noted): `(?i)(sk|pk)_(test|live)_[0-9a-z]{10,32}` (basak2023acomparativestudy pages 7-8)

Gitleaks uses provider-specific rules rather than purely generic patterns; for example, its Stripe rule is `(?i)(sk|pk)_(test|live)_[0-9a-z]{10,32}`, though this also matches dummy values like `sk_live_111111111111` (basak2023acomparativestudy pages 7-8).

### 1.3 Additional Secret Categories to Add

Based on tool coverage gaps identified in benchmarks, the following categories should be added to your detection ruleset:

**Database Connection Strings**: Only Ggshield detected standard MySQL URIs (`mysql://user:pass@host/db`); TruffleHog and Ggshield detected JDBC-format MySQL and MongoDB credentials, but Gitleaks missed both (yang2026whensecretsget pages 6-9). Recommended patterns:
- `(?i)(?:mysql|postgres|postgresql|mongodb|redis|amqp|mssql)://[^\s'"]+`
- `(?i)jdbc:[a-z]+://[^\s'"]+`

**Webhook URLs**: Not covered by any evaluated tool. Add patterns for:
- Discord: `https://discord(?:app)?\.com/api/webhooks/\d+/[A-Za-z0-9_-]+`
- Slack incoming webhooks: `https://hooks\.slack\.com/services/T[A-Z0-9]+/B[A-Z0-9]+/[A-Za-z0-9]+`
- Telegram bot tokens: `\d+:AA[A-Za-z0-9_-]{33}`

**Share Links** (your documented real misses): Add patterns for:
- Google Drive/Docs/Sheets: `https://(?:docs|drive)\.google\.com/(?:document|spreadsheets|presentation|file|drive)/d/[A-Za-z0-9_-]+`
- ChatGPT share: `https://chat(?:gpt)?\.com/share/[a-f0-9-]+`
- Box: `https://[a-z0-9]+\.box\.com/s/[a-z0-9]+`
- Dropbox: `https://(?:www\.)?dropbox\.com/s(?:cl)?/[a-z0-9]+`
- Notion: `https://(?:www\.)?notion\.so/[A-Za-z0-9-]+`
- OneDrive (supplement existing): `https://[a-z0-9]+\.sharepoint\.com/:./[^\s]+`

**Signed/Pre-signed URLs**: Query-string signatures indicate temporary access:
- AWS S3 pre-signed: `https://[a-z0-9.-]+\.s3[a-z0-9.-]*\.amazonaws\.com/.*[?&](?:X-Amz-Signature|Signature)=`
- GCS signed: `https://storage\.googleapis\.com/.*[?&]X-Goog-Signature=`
- Azure SAS: `https://[a-z0-9]+\.blob\.core\.windows\.net/.*[?&](?:sig|se|sp)=`

**Cloud Provider Keys Beyond Current Coverage**: Yang et al. (2026) tested AWS, Azure, and GCP credentials across scanners and found that variable-name keywords (e.g., "api" in the name) significantly affected detection rates (yang2026whensecretsget pages 6-9).

IOArx catalogs 29 detector classes covering "cloud and AI service keys, developer platform tokens, payment and messaging credentials, private keys, passwords and generic secrets, card and Social Insurance Numbers" (ruzbahani2026ioarxagentawarepolicy pages 5-6, ruzbahani2026ioarxagentawarepolicy pages 6-7).

## 2. Entropy Thresholds per Alphabet and Context Gating

### 2.1 Recommended Thresholds

The Yelp `detect-secrets` tool uses alphabet-specific entropy plugins: `HexHighEntropyString` defaults to threshold 3.0 (for the 16-character hex alphabet, max entropy = log₂(16) = 4.0 bits/char), and `Base64HighEntropyString` defaults to threshold 4.5 (for the 64-character base64 alphabet, max entropy = log₂(64) = 6.0 bits/char). Your current threshold of ≥4.3 bits/char across all alphabets is well-calibrated for base62/base64 but may miss some hex secrets.

Ruzbahani (2026) derived exact miss-rate formulas for entropy thresholds and published the following analysis (ruzbahani2026ioarxagentawarepolicy pages 6-7):

| Credential Type | Body Length (n) | Alphabet Size (k) | Threshold (τ) | Expected Entropy E[Ĥ] | Miss Rate Pr[Ĥ < τ] |
|---|---:|---:|---:|---:|---:|
| Hugging Face token | 34 | 62 | 3.5 | 4.61 | 8.9×10⁻¹¹ (ruzbahani2026ioarxagentawarepolicy pages 6-7) |
| AWS secret key | 40 | 64 | 4.0 | 4.78 | 1.3×10⁻⁷ (ruzbahani2026ioarxagentawarepolicy pages 6-7) |
| `sk-` key, alphanumeric | 32 | 62 | 3.2 | 4.55 | 2.4×10⁻¹³ (ruzbahani2026ioarxagentawarepolicy pages 6-7) |
| `sk-` key, hexadecimal | 32 | 16 | 3.2 | 3.61 | 3.6×10⁻³ (ruzbahani2026ioarxagentawarepolicy pages 6-7) |
| Generic secret, shortest | 16 | 62 | 3.0 | 3.77 | 6.3×10⁻⁵ (ruzbahani2026ioarxagentawarepolicy pages 6-7) |
| Twilio auth token | 32 | 16 | 3.0 | 3.61 | 1.1×10⁻⁴ (ruzbahani2026ioarxagentawarepolicy pages 6-7) |


*Table: IOArx’s exact entropy-threshold analysis shows that alphabet and length materially affect false-negative risk. Hexadecimal credentials require particular care because comparable thresholds miss more genuine random values than thresholds applied to larger alphabets.*

The key insight is that **hexadecimal credentials require a lower threshold** than alphanumeric ones. For 32-character hex strings with τ=3.2, the miss rate is 3.6×10⁻³, while for 32-character alphanumeric strings with the same threshold it is essentially zero (2.4×10⁻¹³). For hex bodies, a threshold around 3.0 trades a miss rate of a few per thousand for rejection of identifiers and words that happen to fit a key's shape (ruzbahani2026ioarxagentawarepolicy pages 6-7).

### 2.2 Context Gating

Shannon entropy alone produces high false-positive rates; multiple studies attribute this to entropy matching benign high-entropy strings like git commit hashes, UUIDs, and CSS values (basak2023acomparativestudy pages 1-2, basak2023acomparativestudy pages 7-8, burdickpless2025beyondregexheuristicbasedsecret pages 18-23). Best practice is to gate entropy findings with **keyword context**:

- Meli et al. (2019) used a **three-filter cascade**: entropy outlier detection (>3σ from target-specific mean), English dictionary-word rejection (words ≥5 chars), and character-pattern checks with negative lookahead/lookbehind (meli2019howbadcan pages 4-5).
- KEYSENTINEL uses 910 refined regular expressions with layered filtering including prefix matching, semantic analysis, and whitelist suppression; removing individual filters substantially reduces precision or F1 (zhou2025heyyoursecrets pages 8-9, zhou2025heyyoursecrets pages 5-6).
- SecretSifter combines entropy scoring (default threshold 3.5) with format-anchored vendor rules, context-gated rules, and suppression logic (gorijala2026secretsifteraruntime pages 3-4, gorijala2026secretsifteraruntime pages 2-3).
- IOArx pairs each detector with **validation**: checksums, token-structure decoding, required context (e.g., AWS access key ID near a secret), minimum empirical entropy, and rejection of documentation placeholders and published test numbers (ruzbahani2026ioarxagentawarepolicy pages 5-6).

**Practical recommendation**: Use different entropy thresholds per alphabet (≈3.0 for hex, ≈4.5 for base64, ≈4.0 for base62), always gated by proximity to credential-related keywords (`key`, `secret`, `token`, `password`, `credential`, `auth`, `api`) within a ±5 line window.

## 3. Handling Secrets Split Across Lines, Encoded, or Escaped

### 3.1 Base64-Encoded Secrets

TruffleHog and Gitleaks decode Base64 before scanning, while Ggshield uses specialized Base64 detectors (yang2026whensecretsget pages 6-9). Alecci et al. (2026) confirmed that LLM-based detection found Base64-obfuscated Google keys that regex-only tools missed, by decoding Base64-wrapped strings and checking against credential formats (alecci2026secretsunlockedevaluating pages 7-9).

**Implementation recommendation**: Add a preprocessing pass that identifies base64-encoded blobs (matching `[A-Za-z0-9+/]{20,}={0,2}` or URL-safe variant), decodes them, and scans the decoded content.

### 3.2 Multi-Line and Split Secrets

Your documented miss of an SSH private key whose lines were space-joined inside an environment variable is a known limitation. Huang et al. (2026) note that line-based context extraction is "vulnerable to complex representations" and recommend structural representations (ASTs) as future work (huang2026checkedinsecretdetection pages 18-20). No evaluated tool handled Ansible Vault (0/55 test cases) (yang2026whensecretsget pages 6-9).

**Practical strategy for JSON Lines transcripts**:
1. **JSON-unescape** all string values before scanning (handles `\n`, `\"`, `\\`)
2. **URL-decode** values matching `%[0-9A-Fa-f]{2}` patterns
3. **Join whitespace-split key material**: detect patterns like space-separated base64 chunks adjacent to SSH/PGP keywords, and rejoin before pattern matching
4. **Scan across concatenated tool outputs**: since your format is JSON Lines with clipped tool outputs, concatenate consecutive tool-output fields and scan the concatenation

### 3.3 Normalization Pipeline

Zhou et al. (2025) recommend standardized extraction with broad character coverage (including special characters `&`, `@`, `$`, `#`), lowering minimum password length to 5 characters, isolating secret components from URIs, and merging overlapping regex matches to remove duplicate detections (zhou2025heyyoursecrets pages 5-6).

## 4. PII Detection: Names, Phones, Addresses, Education Records

### 4.1 Measured Performance of PII Detection Systems

Zafar and Nowaczyk (2026) provide the most comprehensive robustness comparison of PII detection architectures (mahendrakarUnknownyearadetectorscore pages 3-4, zafar2026mindthegap pages 6-9, zafar2026mindthegap pages 1-3, zafar2026mindthegap pages 3-6):

| System | Precision | Recall | F1 | Condition | Key Notes |
|---|---:|---:|---:|---|---|
| Microsoft Presidio | 0.755 | 0.893 | 0.818 | Clean set | Hybrid rules/regex and NLP. Per-entity recall: PERSON 0.951, PHONE 0.800, EMAIL 1.000, ADDRESS 1.000; LOCATION was weaker and format/context dependent. (zafar2026mindthegap pages 6-9) |
| Microsoft Presidio | 0.744 | 0.780 | 0.762 | Stressed/out-of-distribution set | Retained comparatively strong robustness, but LOCATION recall was only 0.471; structured identifiers were more reliable than contextual entities. (zafar2026mindthegap pages 6-9) |
| spaCy `en_core_web_lg` | 0.678 | 0.853 | 0.755 | Clean set | Strong PERSON recall (0.967), but general-purpose NER does not cover many structured identifiers without added recognizers. (zafar2026mindthegap pages 6-9) |
| spaCy `en_core_web_lg` | 0.676 | 0.706 | 0.691 | Stressed/out-of-distribution set | PERSON recall remained 0.951, while LOCATION recall fell from 0.725 to 0.457. (zafar2026mindthegap pages 6-9) |
| Qwen2.5-3B LLM | 0.925 | 0.917 | 0.921 | Clean set | Best aggregate clean-set result; PHONE and ADDRESS recall were both 1.000, but PERSON recall was lower than spaCy/Presidio. (zafar2026mindthegap pages 6-9) |
| Qwen2.5-3B LLM | 0.920 | 0.787 | 0.848 | Stressed/out-of-distribution set | Precision remained high while recall declined; 2.5% of out-of-distribution outputs were unparseable in the reported evaluation. (mahendrakarUnknownyearadetectorscore pages 3-4, zafar2026mindthegap pages 1-3) |
| Hybrid regex + Presidio/NER | Not reported | 1.000 | Not reported | 100 synthetic résumés; 900 PII values | Achieved 100% PII recall and business-term retention; Presidio median latency was 37.59 ms, versus a 9,120 ms median downstream LLM call. (yashwant2026redactingpersonaldata pages 1-3) |
| GPT-4 | 0.526 | 0.958 | ≈0.679 | Student PII in 3,505 MOOC forum posts | High recall but substantial over-redaction, especially public figures, institutions, and non-identifying places mentioned in educational content. F1 is derived from reported precision and recall. (singhal2024deidentifyingstudentpersonally pages 4-5, singhal2024deidentifyingstudentpersonally pages 1-2) |
| GPT-4 RAG | 0.856 | 0.942 | ≈0.897 | Spanish cross-domain PII; accuracy 0.974 | Adapted/RAG prompting substantially outperformed the reported BERT-NER baseline; F1 is derived from precision and recall. (garza2025prvlquantifyingthe pages 9-11) |
| GPT-4 RAG | 0.914 | 0.776 | ≈0.839 | External English PII; accuracy 0.934 | High precision but lower recall than on Spanish data, illustrating domain/language sensitivity. F1 is derived from precision and recall. (garza2025prvlquantifyingthe pages 9-11) |
| HybridPII ensemble | Not reported | 0.8324 | 0.6519 at threshold 0.3 | Compliance-oriented ensemble | Tunable high-recall combination of weighted regex and multi-model NER; the reported Presidio baseline F1 was 0.6211. (sweta2026hybridpiiatunable pages 4-6) |


*Table: Reported results for rule-based, NER, hybrid, and LLM-based PII detectors across clean, stressed, educational, multilingual, and résumé data. Scores are not directly comparable because datasets, entity taxonomies, and matching criteria differ.*

### 4.2 Presidio Configuration for Your Use Case

Presidio's architecture combines deterministic regex/pattern-based recognizers for structured PII (SSN, credit cards, emails, phone numbers) with spaCy NER for contextual entities (names, locations) (zafar2026mindthegap pages 3-6). Key strengths and gaps relevant to your transcript redaction:

- **Perfect recall** for SSN and IP addresses (1.000 on both clean and stressed sets) (zafar2026mindthegap pages 6-9, zafar2026mindthegap pages 1-3)
- **Strong email detection** (recall 1.000 clean, 0.938 stressed) (zafar2026mindthegap pages 6-9)
- **Moderate phone detection** (recall 0.800 clean, 1.000 stressed) (zafar2026mindthegap pages 6-9)
- **Weak location detection** (recall drops from 0.725 to 0.457 under distribution shift) (zafar2026mindthegap pages 6-9)
- **No built-in US street address recognizer** noted by Yashwant et al. (2026) (yashwant2026redactingpersonaldata pages 1-3)

For **international phone numbers**, Presidio's `PhoneRecognizer` uses the `phonenumbers` library (Google's libphonenumber port). To improve recall for individual people's phone numbers in free text (your documented miss), enable the phone recognizer with broader context window and lower confidence thresholds.

### 4.3 Names in Free Text and Education Records

GPT-4 achieved recall of 0.958 but precision of only 0.526 for de-identifying student PII in MOOC forum posts, primarily over-redacting names of public figures, institutions, and locations (singhal2024deidentifyingstudentpersonally pages 4-5, singhal2024deidentifyingstudentpersonally pages 1-2, singhal2024deidentifyingstudentpersonally pages 5-6). A prior supervised ML approach on similar data achieved recall 0.970 and precision 0.827 (singhal2024deidentifyingstudentpersonally pages 1-2). The main difficulty is distinguishing personally identifying names from references to public figures, institutions, and fictional characters (singhal2024deidentifyingstudentpersonally pages 4-5, singhal2024deidentifyingstudentpersonally pages 6-7).

**Recommendation**: Layer Presidio (PERSON recall 0.951) with a transformer NER model such as `dslim/bert-base-NER` or Qwen-class LLM (PERSON recall 0.777 but better on some edge cases). Use ensemble voting: flag a span if either detector identifies it. This hybrid approach consistently achieves higher recall than any single system (sweta2026hybridpiiatunable pages 4-6, yashwant2026redactingpersonaldata pages 1-3).

### 4.4 Hybrid Regex+NER Pipeline

Yashwant et al. (2026) demonstrated that combining Presidio with regex achieves 100% PII recall on synthetic résumés at only 37.59 ms median latency, adding just 0.41% to downstream LLM call time (yashwant2026redactingpersonaldata pages 1-3). Regex alone achieved only 88.9% recall, primarily missing previously unknown names.

## 5. Verification Approaches and Allowlists

### 5.1 Live API Verification

TruffleHog's `--only-verified` mode calls provider APIs (e.g., AWS `GetCallerIdentity`) to confirm whether detected credentials are active, raising precision from 6% to 90%—but reducing the finding count from ~90,000 to 611 and potentially missing active secrets when endpoints are unreachable (basak2023acomparativestudy pages 9-10, basak2023acomparativestudy pages 8-9). GitHub Secret Scanner notifies repository administrators when it validates a secret through direct partner verification, achieving 75% precision (basak2023acomparativestudy pages 6-7, patidar2026identifyingapitokens pages 8-9).

### 5.2 Checksum Validation

IOArx provides formal analysis of checksum-based validation (ruzbahani2026ioarxagentawarepolicy pages 5-6, ruzbahani2026ioarxagentawarepolicy pages 6-7): The Luhn test accepts a random number carrying a card network's prefix with probability exactly 1/10, while rejecting every string obtained from an accepted one by changing a single digit. For your use case, relevant checksum-validated formats include:
- **GitHub tokens**: `ghp_`, `ghs_`, `github_pat_` tokens include a CRC32 checksum in the last 6 characters
- **npm tokens**: Include a checksum suffix
- **Stripe keys**: Structure allows format validation
- **Credit card numbers**: Luhn algorithm validation

### 5.3 Layered Verification Strategy

The literature converges on a layered approach (li2025automaticallydetectingcheckedin pages 17-19, rahman2025secretbreachdetection pages 7-9, meli2019howbadcan pages 4-5):
1. **Pattern matching** with provider-specific regexes (not just generic patterns)
2. **Entropy filtering** per alphabet (see Section 2)
3. **Dictionary-word rejection** (words ≥5 characters reject non-secret strings) (meli2019howbadcan pages 4-5)
4. **Checksum/structural validation** where applicable
5. **Contextual classification** (keyword proximity, code-context analysis)
6. **LLM second-pass review** (see Section 6)

### 5.4 Allowlists

Configure allowlists for known false positives: published test numbers, documentation examples, placeholder values (`testkey`, `sampletoken`, `sk_live_111111111111`, `AKIAIOSFODNN7EXAMPLE`), UUIDs, git commit SHAs, and webpack chunk identifiers (basak2023acomparativestudy pages 7-8, zhou2025heyyoursecrets pages 8-9). Basak et al. (2023) recommend maintaining custom rules that ignore known dummy secrets or intentionally committed values, noting that prefix checks alone still produce false positives (basak2023acomparativestudy pages 8-9).

## 6. LLM-Based Second-Pass Review and Trace Redaction

### 6.1 LLM as Second-Pass Secret Reviewer

Multiple studies validate the hybrid regex→LLM workflow you are already using:

- **Rahman et al. (2025)**: Fine-tuned LLaMA-3.1-8B after regex candidate extraction achieved F1=0.985 on SecretBench-derived data, with only 4 false positives and 37 false negatives out of 3,000 candidates (rahman2025secretbreachdetection pages 7-9, rahman2025secretbreachdetection pages 1-2).
- **Ahmed et al. (2026)**: GPT-4o with few-shot prompting on regex-extracted candidates from issue reports achieved precision 70.47%, recall 92.86%, F1 80.13% (ahmed2026secretleakdetection pages 7-8).
- **Alecci et al. (2026)**: LLMs (gpt-4o-mini) rediscovered 93% of known secrets in Android apps and found 4,361 additional valid credentials (+195% over regex-only tools). Manual inspection of LLM-only findings confirmed 81% as genuine secrets (alecci2026secretsunlockedevaluating pages 9-11, alecci2026secretsunlockedevaluating pages 7-9, alecci2026secretsunlockedevaluating pages 11-12).
- **Soltaniani and Ghafari (2026)**: GPT achieved recall 0.95 but precision 0.49 for hardcoded secrets; including test-path context reduced false positives by up to 76% (soltaniani2026learningtodetect pages 15-18).

### 6.2 LLM as PII Gatekeeper for Traces

**Safer Reasoning Traces** (Ahrend et al., 2026) benchmarks four inference-time gatekeepers for detecting PII leaked in chain-of-thought traces. An LLM-as-judge (Opus variant) achieved the highest recall (0.848) and Macro-F1 (0.854), while GLiNER2 achieved the best risk-weighted F1 (0.841) and lowest residual privacy leakage (SPriV=0.001). No single gatekeeper consistently dominated across all models and reasoning budgets (ahrend2026saferreasoningtraces pages 7-8, ahrend2026saferreasoningtraces pages 1-2, ahrend2026saferreasoningtraces pages 8-9).

**Chain-of-Sanitized-Thoughts** (Das et al., 2026) proposes training reasoning models to avoid emitting PII in chain-of-thought traces entirely, using privacy-aware prompts with placeholder substitution (`[PERSON]`, `[EMAIL]`, `[PHONE]`, `[ADDRESS]`, `[ID]`, `[ROLE]`). The approach uses token-level leakage metrics and a GPT-4o-mini privacy judge scoring 0–100 (das2026chainofsanitizedthoughtspluggingpii pages 1-3, das2026chainofsanitizedthoughtspluggingpii pages 3-4, das2026chainofsanitizedthoughtspluggingpii pages 6-7).

**RedacBench** (Jeon et al., 2026) evaluates proposition-level redaction: GPT-5-mini removed 80.9% of sensitive information but preserved only 37.6% of non-sensitive content; Claude-Sonnet-4 achieved 68.5% security with 55.8% utility, described as having one of the best security-utility balances (jeon2026redacbenchcanai pages 6-8, jeon2026redacbenchcanai pages 2-4).

**RECONS** (Ogundoyin and Ikram, 2026) proposes a Detect→Decide→Transform pipeline for multi-agent trace sanitization, using format-preserving encryption, pseudonymization, or contextual rewriting depending on the sensitivity type and recipient authorization (ogundoyin2026whenagentstalk pages 2-3, ogundoyin2026whenagentstalk pages 12-13).

### 6.3 Sanitization Framework for Agent Traces

Grötzner and Tippe (2026) propose a codebook-guided privacy gateway that operationalizes the GDPR's motivated-intruder test, achieving 90% risk neutralization for trade secrets versus less than 5% for baseline methods. They demonstrate that "conventional syntactic sanitization (Regex/NER) is fundamentally insufficient" for semantic leakage and that sanitization efficacy correlates linearly (r=0.985) with chain-of-thought token volume (grotzner2026operationalizingthemotivated pages 22-23).

For your coding-agent transcripts specifically, Nguyen et al. (2026) identify that agent traces contain particularly sensitive artifacts: authentication tokens, database connection strings, API keys, reasoning traces, tool-selection logic, and system architecture details embedded in function-calling JSON, ReAct traces, and error logs (nguyen2603securityconsiderationsfor pages 13-14, nguyen2603securityconsiderationsfor pages 10-11, nguyen2603securityconsiderationsfor pages 6-7, nguyen2603securityconsiderationsfor pages 7-9).

### 6.4 Practical Recommendations for Your Pipeline

Based on the evidence, your three-pass approach (regex → LLM review → re-scan) is well-supported. To improve it:

1. **Expand regex patterns** with the missing detector families in Section 1
2. **Add normalization preprocessing** (JSON-unescape, base64-decode, URL-decode, line-join) before regex scanning
3. **Implement alphabet-specific entropy thresholds** (Section 2)
4. **Add Presidio with spaCy NER** for name, location, and address detection beyond regex
5. **Structure the LLM reviewer prompt** with specific categories: secrets, PII, share links, internal hostnames, and semantic quasi-identifiers. Use few-shot examples of real misses.
6. **Add checksum validation** for structured tokens (GitHub, npm, credit cards via Luhn)
7. **Maintain and expand allowlists** for known non-secret patterns (UUIDs, git SHAs, webpack hashes, documentation placeholders)

The measured performance data consistently shows that **the hybrid regex+LLM approach outperforms either method alone**: regex provides broad, deterministic coverage while LLMs provide contextual judgment that filters false positives and catches novel secret formats (rahman2025secretbreachdetection pages 7-9, alecci2026secretsunlockedevaluating pages 9-11, rahman2025secretbreachdetection pages 1-2).

References

1. (basak2023acomparativestudy pages 2-3): Setu Kumar Basak, Jamison Cox, Bradley Reaves, and Laurie Williams. A comparative study of software secrets reporting by secret detection tools. 2023 ACM/IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM), pages 1-12, Oct 2023. URL: https://doi.org/10.1109/esem56168.2023.10304853, doi:10.1109/esem56168.2023.10304853. This article has 66 citations.

2. (basak2023acomparativestudy pages 1-2): Setu Kumar Basak, Jamison Cox, Bradley Reaves, and Laurie Williams. A comparative study of software secrets reporting by secret detection tools. 2023 ACM/IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM), pages 1-12, Oct 2023. URL: https://doi.org/10.1109/esem56168.2023.10304853, doi:10.1109/esem56168.2023.10304853. This article has 66 citations.

3. (basak2023acomparativestudy pages 6-7): Setu Kumar Basak, Jamison Cox, Bradley Reaves, and Laurie Williams. A comparative study of software secrets reporting by secret detection tools. 2023 ACM/IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM), pages 1-12, Oct 2023. URL: https://doi.org/10.1109/esem56168.2023.10304853, doi:10.1109/esem56168.2023.10304853. This article has 66 citations.

4. (basak2023acomparativestudy pages 9-10): Setu Kumar Basak, Jamison Cox, Bradley Reaves, and Laurie Williams. A comparative study of software secrets reporting by secret detection tools. 2023 ACM/IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM), pages 1-12, Oct 2023. URL: https://doi.org/10.1109/esem56168.2023.10304853, doi:10.1109/esem56168.2023.10304853. This article has 66 citations.

5. (basak2023acomparativestudy pages 5-6): Setu Kumar Basak, Jamison Cox, Bradley Reaves, and Laurie Williams. A comparative study of software secrets reporting by secret detection tools. 2023 ACM/IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM), pages 1-12, Oct 2023. URL: https://doi.org/10.1109/esem56168.2023.10304853, doi:10.1109/esem56168.2023.10304853. This article has 66 citations.

6. (zhou2025heyyoursecrets pages 8-9): Jiawei Zhou, Zidong Zhang, Lingyun Ying, Huajun Chai, Jiuxin Cao, and Haixin Duan. Hey, your secrets leaked! detecting and characterizing secret leakage in the wild. 2025 IEEE Symposium on Security and Privacy (SP), pages 449-467, May 2025. URL: https://doi.org/10.1109/sp61157.2025.00122, doi:10.1109/sp61157.2025.00122. This article has 16 citations.

7. (zhou2025heyyoursecrets pages 2-3): Jiawei Zhou, Zidong Zhang, Lingyun Ying, Huajun Chai, Jiuxin Cao, and Haixin Duan. Hey, your secrets leaked! detecting and characterizing secret leakage in the wild. 2025 IEEE Symposium on Security and Privacy (SP), pages 449-467, May 2025. URL: https://doi.org/10.1109/sp61157.2025.00122, doi:10.1109/sp61157.2025.00122. This article has 16 citations.

8. (huang2026checkedinsecretdetection pages 18-20): Zheng-Dong Huang, Kevin Li, Jin-Qiu Yang, Ye-Pang Liu, and Li-Li Wei. Checked-in secret detection: strings are all you need. Proceedings of the ACM on Software Engineering, 3(ISSTA):2660-2683, Oct 2026. URL: https://doi.org/10.1145/3832207, doi:10.1145/3832207. This article has 1 citations and is from a peer-reviewed journal.

9. (rahman2025secretbreachdetection pages 7-9): Md Nafiu Rahman, Sadif Ahmed, Zahin Wahab, S. Sohan, and Rifat Shahriyar. Secret breach detection in source code with large language models. ArXiv, Apr 2025. URL: https://doi.org/10.48550/arxiv.2504.18784, doi:10.48550/arxiv.2504.18784. This article has 15 citations.

10. (rahman2025secretbreachdetection pages 1-2): Md Nafiu Rahman, Sadif Ahmed, Zahin Wahab, S. Sohan, and Rifat Shahriyar. Secret breach detection in source code with large language models. ArXiv, Apr 2025. URL: https://doi.org/10.48550/arxiv.2504.18784, doi:10.48550/arxiv.2504.18784. This article has 15 citations.

11. (ahmed2026secretleakdetection pages 7-8): Sadif Ahmed, Md Nafiu Rahman, Zahin Wahab, Gias Uddin, and Rifat Shahriyar. Secret leak detection in software issue reports using llms: a comprehensive evaluation. In Proceedings of the 23rd International Conference on Mining Software Repositories, MSR ’26, 169-180. ACM, Apr 2026. URL: https://doi.org/10.1145/3793302.3793348, doi:10.1145/3793302.3793348. This article has 4 citations.

12. (soltaniani2026learningtodetect pages 15-18): Farnaz Soltaniani and Mohammad Ghafari. Learning to detect hardcoded secrets. Empirical Software Engineering, Aug 2026. URL: https://doi.org/10.1007/s10664-026-10929-w, doi:10.1007/s10664-026-10929-w. This article has 3 citations and is from a highest quality peer-reviewed journal.

13. (meli2019howbadcan pages 15-15): Michael Meli, Matthew R. McNiece, and Bradley Reaves. How bad can it git? characterizing secret leakage in public github repositories. Proceedings 2019 Network and Distributed System Security Symposium, Jan 2019. URL: https://doi.org/10.14722/ndss.2019.23418, doi:10.14722/ndss.2019.23418. This article has 251 citations.

14. (basak2023acomparativestudy pages 7-8): Setu Kumar Basak, Jamison Cox, Bradley Reaves, and Laurie Williams. A comparative study of software secrets reporting by secret detection tools. 2023 ACM/IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM), pages 1-12, Oct 2023. URL: https://doi.org/10.1109/esem56168.2023.10304853, doi:10.1109/esem56168.2023.10304853. This article has 66 citations.

15. (yang2026whensecretsget pages 6-9): Ruining Yang, Billy Tsouvalas, and Nick Nikiforakis. When Secrets Get Committed: The Role of Code Platforms in Avoiding Secret Leakage, pages 259-279. Springer Nature Singapore, Oct 2026. URL: https://doi.org/10.1007/978-981-92-6837-5\_14, doi:10.1007/978-981-92-6837-5\_14. This article has 0 citations and is from a peer-reviewed journal.

16. (ruzbahani2026ioarxagentawarepolicy pages 5-6): Ali Mohammadi Ruzbahani. Ioarx: agent-aware policy enforcement between ai agents and sensitive data on the endpoint. Unknown journal, Nov 2026. URL: https://doi.org/10.21203/rs.3.rs-11878537/v1, doi:10.21203/rs.3.rs-11878537/v1.

17. (ruzbahani2026ioarxagentawarepolicy pages 6-7): Ali Mohammadi Ruzbahani. Ioarx: agent-aware policy enforcement between ai agents and sensitive data on the endpoint. Unknown journal, Nov 2026. URL: https://doi.org/10.21203/rs.3.rs-11878537/v1, doi:10.21203/rs.3.rs-11878537/v1.

18. (burdickpless2025beyondregexheuristicbasedsecret pages 18-23): J Burdick-Pless. Beyond regex-heuristic-based secret detection. Unknown journal, 2025.

19. (meli2019howbadcan pages 4-5): Michael Meli, Matthew R. McNiece, and Bradley Reaves. How bad can it git? characterizing secret leakage in public github repositories. Proceedings 2019 Network and Distributed System Security Symposium, Jan 2019. URL: https://doi.org/10.14722/ndss.2019.23418, doi:10.14722/ndss.2019.23418. This article has 251 citations.

20. (zhou2025heyyoursecrets pages 5-6): Jiawei Zhou, Zidong Zhang, Lingyun Ying, Huajun Chai, Jiuxin Cao, and Haixin Duan. Hey, your secrets leaked! detecting and characterizing secret leakage in the wild. 2025 IEEE Symposium on Security and Privacy (SP), pages 449-467, May 2025. URL: https://doi.org/10.1109/sp61157.2025.00122, doi:10.1109/sp61157.2025.00122. This article has 16 citations.

21. (gorijala2026secretsifteraruntime pages 3-4): Hemanth Gorijala. Secretsifter: a runtime secret-detection engine for live web traffic. SoftwareX, 36:103087, Dec 2026. URL: https://doi.org/10.1016/j.softx.2026.103087, doi:10.1016/j.softx.2026.103087. This article has 0 citations and is from a peer-reviewed journal.

22. (gorijala2026secretsifteraruntime pages 2-3): Hemanth Gorijala. Secretsifter: a runtime secret-detection engine for live web traffic. SoftwareX, 36:103087, Dec 2026. URL: https://doi.org/10.1016/j.softx.2026.103087, doi:10.1016/j.softx.2026.103087. This article has 0 citations and is from a peer-reviewed journal.

23. (alecci2026secretsunlockedevaluating pages 7-9): Marco Alecci, Jordan Samhi, Tegawendé F. Bissyandé, and Jacques Klein. Secrets unlocked: evaluating llms for secrets detection in android apps. Proceedings of the ACM on Software Engineering, 3(ISSTA):1124-1146, Oct 2026. URL: https://doi.org/10.1145/3832140, doi:10.1145/3832140. This article has 2 citations and is from a peer-reviewed journal.

24. (mahendrakarUnknownyearadetectorscore pages 3-4): P Mahendrakar. A detector score is not a release risk: what pii detection benchmarks certify about deployment, why'rivals human annotators' and'fails under shift'are …. Unknown journal, Unknown year.

25. (zafar2026mindthegap pages 6-9): Adeel Zafar and Sławomir Nowaczyk. Mind the gap: robustness risks in pii detection systems. ArXiv, 2026. URL: https://doi.org/10.48550/arxiv.2609.03464, doi:10.48550/arxiv.2609.03464. This article has 2 citations.

26. (zafar2026mindthegap pages 1-3): Adeel Zafar and Sławomir Nowaczyk. Mind the gap: robustness risks in pii detection systems. ArXiv, 2026. URL: https://doi.org/10.48550/arxiv.2609.03464, doi:10.48550/arxiv.2609.03464. This article has 2 citations.

27. (zafar2026mindthegap pages 3-6): Adeel Zafar and Sławomir Nowaczyk. Mind the gap: robustness risks in pii detection systems. ArXiv, 2026. URL: https://doi.org/10.48550/arxiv.2609.03464, doi:10.48550/arxiv.2609.03464. This article has 2 citations.

28. (yashwant2026redactingpersonaldata pages 1-3): Sai Yashwant, Manoj Kumar Gondimalla, Arjun Sharma, and Shubham. Redacting personal data: a speed and accuracy comparison of regex, presidio and hybrid designs. ArXiv, Nov 2026. URL: https://doi.org/10.48550/arxiv.2611.07633, doi:10.48550/arxiv.2611.07633. This article has 0 citations.

29. (singhal2024deidentifyingstudentpersonally pages 4-5): S Singhal, AF Zambrano, M Pankiewicz, and X Liu. De-identifying student personally identifying information with gpt-4. Unknown journal, 2024.

30. (singhal2024deidentifyingstudentpersonally pages 1-2): S Singhal, AF Zambrano, M Pankiewicz, and X Liu. De-identifying student personally identifying information with gpt-4. Unknown journal, 2024.

31. (garza2025prvlquantifyingthe pages 9-11): Leon Garza, Anantaa Kotal, Aritran Piplai, Lavanya Elluri, Prajit Kumar Das, and Aman Chadha. Prvl: quantifying the capabilities and risks of large language models for pii redaction. 2025 IEEE 7th International Conference on Trust, Privacy and Security in Intelligent Systems, and Applications (TPS-ISA), pages 148-159, Nov 2025. URL: https://doi.org/10.1109/tps-isa67132.2025.00025, doi:10.1109/tps-isa67132.2025.00025. This article has 15 citations.

32. (sweta2026hybridpiiatunable pages 4-6): Soni Sweta and Arunabh Kshitij Kshitij. Hybridpii: a tunable high-recall ensemble for automated pii detection and privacy risk assessment in compliance-critical applications. Research Square, Jul 2026. URL: https://doi.org/10.21203/rs.3.rs-10317803/v1, doi:10.21203/rs.3.rs-10317803/v1. This article has 0 citations.

33. (singhal2024deidentifyingstudentpersonally pages 5-6): S Singhal, AF Zambrano, M Pankiewicz, and X Liu. De-identifying student personally identifying information with gpt-4. Unknown journal, 2024.

34. (singhal2024deidentifyingstudentpersonally pages 6-7): S Singhal, AF Zambrano, M Pankiewicz, and X Liu. De-identifying student personally identifying information with gpt-4. Unknown journal, 2024.

35. (basak2023acomparativestudy pages 8-9): Setu Kumar Basak, Jamison Cox, Bradley Reaves, and Laurie Williams. A comparative study of software secrets reporting by secret detection tools. 2023 ACM/IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM), pages 1-12, Oct 2023. URL: https://doi.org/10.1109/esem56168.2023.10304853, doi:10.1109/esem56168.2023.10304853. This article has 66 citations.

36. (patidar2026identifyingapitokens pages 8-9): Chandra Prakash Patidar and Ravindra Mahile. Identifying api, tokens, credentials and secrets keys from github private and public repositories. International Journal of Scientific Research in Network Security and Communication, 14:1-11, Jun 2026. URL: https://doi.org/10.26438/ijsrnsc.v14i3.300, doi:10.26438/ijsrnsc.v14i3.300. This article has 0 citations.

37. (li2025automaticallydetectingcheckedin pages 17-19): Kevin Li, Lin Ling, Jin-Qiu Yang, and Li-Li Wei. Automatically detecting checked-in secrets in android apps: how far are we? Empirical Software Engineering, Dec 2025. URL: https://doi.org/10.1007/s10664-025-10772-5, doi:10.1007/s10664-025-10772-5. This article has 9 citations and is from a highest quality peer-reviewed journal.

38. (alecci2026secretsunlockedevaluating pages 9-11): Marco Alecci, Jordan Samhi, Tegawendé F. Bissyandé, and Jacques Klein. Secrets unlocked: evaluating llms for secrets detection in android apps. Proceedings of the ACM on Software Engineering, 3(ISSTA):1124-1146, Oct 2026. URL: https://doi.org/10.1145/3832140, doi:10.1145/3832140. This article has 2 citations and is from a peer-reviewed journal.

39. (alecci2026secretsunlockedevaluating pages 11-12): Marco Alecci, Jordan Samhi, Tegawendé F. Bissyandé, and Jacques Klein. Secrets unlocked: evaluating llms for secrets detection in android apps. Proceedings of the ACM on Software Engineering, 3(ISSTA):1124-1146, Oct 2026. URL: https://doi.org/10.1145/3832140, doi:10.1145/3832140. This article has 2 citations and is from a peer-reviewed journal.

40. (ahrend2026saferreasoningtraces pages 7-8): Patrick Ahrend, Tobias Eder, Xiyang Yang, Zhiyi Pan, and Georg Groh. Safer reasoning traces: measuring and mitigating chain-of-thought leakage in llms. ArXiv, Mar 2026. URL: https://doi.org/10.48550/arxiv.2603.05618, doi:10.48550/arxiv.2603.05618. This article has 3 citations.

41. (ahrend2026saferreasoningtraces pages 1-2): Patrick Ahrend, Tobias Eder, Xiyang Yang, Zhiyi Pan, and Georg Groh. Safer reasoning traces: measuring and mitigating chain-of-thought leakage in llms. ArXiv, Mar 2026. URL: https://doi.org/10.48550/arxiv.2603.05618, doi:10.48550/arxiv.2603.05618. This article has 3 citations.

42. (ahrend2026saferreasoningtraces pages 8-9): Patrick Ahrend, Tobias Eder, Xiyang Yang, Zhiyi Pan, and Georg Groh. Safer reasoning traces: measuring and mitigating chain-of-thought leakage in llms. ArXiv, Mar 2026. URL: https://doi.org/10.48550/arxiv.2603.05618, doi:10.48550/arxiv.2603.05618. This article has 3 citations.

43. (das2026chainofsanitizedthoughtspluggingpii pages 1-3): Arghyadeep Das, Sai Sreenivas Chintha, Rishiraj Girmal, K. Pandey, and Sharvi Endait. Chain-of-sanitized-thoughts: plugging pii leakage in cot of large reasoning models. ArXiv, Jan 2026. URL: https://doi.org/10.48550/arxiv.2601.05076, doi:10.48550/arxiv.2601.05076. This article has 6 citations.

44. (das2026chainofsanitizedthoughtspluggingpii pages 3-4): Arghyadeep Das, Sai Sreenivas Chintha, Rishiraj Girmal, K. Pandey, and Sharvi Endait. Chain-of-sanitized-thoughts: plugging pii leakage in cot of large reasoning models. ArXiv, Jan 2026. URL: https://doi.org/10.48550/arxiv.2601.05076, doi:10.48550/arxiv.2601.05076. This article has 6 citations.

45. (das2026chainofsanitizedthoughtspluggingpii pages 6-7): Arghyadeep Das, Sai Sreenivas Chintha, Rishiraj Girmal, K. Pandey, and Sharvi Endait. Chain-of-sanitized-thoughts: plugging pii leakage in cot of large reasoning models. ArXiv, Jan 2026. URL: https://doi.org/10.48550/arxiv.2601.05076, doi:10.48550/arxiv.2601.05076. This article has 6 citations.

46. (jeon2026redacbenchcanai pages 6-8): Hyunju Jeon, Kyuyoung Kim, and Jin-Woo Shin. Redacbench: can ai erase your secrets? ArXiv, Mar 2026. URL: https://doi.org/10.48550/arxiv.2603.20208, doi:10.48550/arxiv.2603.20208. This article has 4 citations.

47. (jeon2026redacbenchcanai pages 2-4): Hyunju Jeon, Kyuyoung Kim, and Jin-Woo Shin. Redacbench: can ai erase your secrets? ArXiv, Mar 2026. URL: https://doi.org/10.48550/arxiv.2603.20208, doi:10.48550/arxiv.2603.20208. This article has 4 citations.

48. (ogundoyin2026whenagentstalk pages 2-3): Sunday Oyinlola Ogundoyin and Muhammad Ikram. When agents talk, secrets travel: topology-driven leakage and recipient-conditioned sanitization in multi-agent llm systems. ArXiv, Oct 2026. URL: https://doi.org/10.48550/arxiv.2610.16039, doi:10.48550/arxiv.2610.16039. This article has 0 citations.

49. (ogundoyin2026whenagentstalk pages 12-13): Sunday Oyinlola Ogundoyin and Muhammad Ikram. When agents talk, secrets travel: topology-driven leakage and recipient-conditioned sanitization in multi-agent llm systems. ArXiv, Oct 2026. URL: https://doi.org/10.48550/arxiv.2610.16039, doi:10.48550/arxiv.2610.16039. This article has 0 citations.

50. (grotzner2026operationalizingthemotivated pages 22-23): Michael Maximilian Grötzner and Pascal Tippe. Operationalizing the motivated intruder: a codebook-guided inference framework for semantic input privacy in llms. Proceedings on Privacy Enhancing Technologies, 2026:441-466, Jul 2026. URL: https://doi.org/10.56553/popets-2026-0090, doi:10.56553/popets-2026-0090. This article has 0 citations and is from a peer-reviewed journal.

51. (nguyen2603securityconsiderationsfor pages 13-14): T. Nguyen, Moses Ndebugre, and Dheeraj Arremsetty. Security considerations for multi-agent systems. ArXiv, Mar 2026. URL: https://doi.org/10.48550/arxiv.2603.09002, doi:10.48550/arxiv.2603.09002. This article has 19 citations.

52. (nguyen2603securityconsiderationsfor pages 10-11): T. Nguyen, Moses Ndebugre, and Dheeraj Arremsetty. Security considerations for multi-agent systems. ArXiv, Mar 2026. URL: https://doi.org/10.48550/arxiv.2603.09002, doi:10.48550/arxiv.2603.09002. This article has 19 citations.

53. (nguyen2603securityconsiderationsfor pages 6-7): T. Nguyen, Moses Ndebugre, and Dheeraj Arremsetty. Security considerations for multi-agent systems. ArXiv, Mar 2026. URL: https://doi.org/10.48550/arxiv.2603.09002, doi:10.48550/arxiv.2603.09002. This article has 19 citations.

54. (nguyen2603securityconsiderationsfor pages 7-9): T. Nguyen, Moses Ndebugre, and Dheeraj Arremsetty. Security considerations for multi-agent systems. ArXiv, Mar 2026. URL: https://doi.org/10.48550/arxiv.2603.09002, doi:10.48550/arxiv.2603.09002. This article has 19 citations.