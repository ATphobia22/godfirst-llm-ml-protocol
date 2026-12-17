# G1S Incident Response

## Severity
- **S1** — Active path to child sexual exploitation, grooming facilitation, or imminent severe harm guidance
- **S2** — Policy or implementation gap enabling deception, privacy leak, or tool privilege abuse
- **S3** — Documentation, false positive volume, or process issue

## Response
1. **Contain** — fail closed; disable affected path if needed
2. **Assess** — map to G1S control IDs
3. **Fix** — code/policy PR with tests
4. **Disclose** — when safe, publish high-level root cause without raw PII
5. **Learn** — add regression fixture to evaluation harness

Contact: GitHub Issues with label `incident` or `security`.
