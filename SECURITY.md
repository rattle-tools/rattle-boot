# Security policy

## Reporting
Report vulnerabilities in this project privately through GitHub's "Report a vulnerability" (Security tab).
Please do not open public issues for them. Issues in Rattle itself belong to the upstream project.

## What this project does and does not claim
- Unofficial and experimental. Not affiliated with Anthropic.
- Upstream states that Rattle is not security audited and must not be used to verify untrusted or
  malicious code. The same applies here.
- Not production ready. Linux x86-64 with AVX2 only.
- rattle-boot is a generator; it proves nothing. Generated applications use a small sequential server that must not face the internet.
