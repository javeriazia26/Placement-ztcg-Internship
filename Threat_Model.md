## 1. Scope and assumptions
Scope: authentication, resume uploads, employer tenant isolation and Ed25519
certificate signing on a job placement platform.
Assumptions: web app with API, database, file storage and a separate signing
service. Users are students, employers, admins and public certificate verifiers.

## 2. Trust boundaries and data flow
[PUBLIC]        Visitor / Verifier / Attacker
                        | HTTPS
======================= B1: internet to application
[AUTHENTICATED] Web API <--> Database (rows separated by company_id)
                Web API <--> Private file storage (resumes)
                   |  \
                   |   \===== B3: signing requests only =====
                   |    [KEY CUSTODY] Signing service + private key
======================= B2: admin access (role + 2FA)
[ADMIN]         Admin panel

Data flows:
1. User sends credentials -> API returns session cookie (B1)
2. Student uploads resume -> checked, scanned, stored privately (B1)
3. Employer requests applicant -> API checks company ownership
4. API sends certificate data -> signing service returns signature (B3)
5. Verifier checks certificate with public key and issuance registry (B1)

## 3. STRIDE threats
| ID | Threat | STRIDE | Likelihood/Impact | Priority |
|---|---|---|---|---|
| T-01 | Employer A reads B's applicants (IDOR) | Information disclosure | High/High | P0 |
| T-02 | Stolen session token replayed | Spoofing | Med/High | P0 |
| T-03 | Polyglot or disguised resume uploaded | Tampering | Med/High | P0 |
| T-04 | Signing key stolen, certificates forged | Spoofing | Low/Critical | P0 |
| T-05 | Botnet floods login and upload | Denial of service | Med/High | P1 |
| T-06 | Student sends role=admin | Elevation of privilege | Med/Critical | P0 |
| T-07 | Reset link guessed or stolen | Spoofing | Med/High | P0 |
| T-08 | Certificate name or grade edited | Tampering | Med/High | P0 |
| T-09 | Employer denies rejecting an applicant | Repudiation | Low/Med | P2 |
| T-10 | Admin denies issuing a certificate | Repudiation | Low/High | P1 |
| T-11 | Personal data or tokens leak via logs | Information disclosure | Med/High | P1 |
| T-12 | Huge uploads fill storage | Denial of service | Med/Med | P1 |
| T-13 | Error messages reveal registered emails | Information disclosure | High/Low | P2 |

## 4. Controls and verification (OWASP ASVS v5.0.0)
| ID | Control | ASVS | How to verify |
|---|---|---|---|
| T-01 | Server-side company ownership check | 8.2.2, 8.4.1 | A requests B's applicant: 404 |
| T-02 | Secure, HttpOnly, SameSite cookies; server-side sessions; 30 min idle expiry | 3.3.1, 3.3.2, 3.3.4, 7.4.1 | Reuse token after logout: 401 |
| T-03 | PDF only, content check, malware scan, random filename, private storage | 5.2.2, 5.3.2, 5.4.3 | Upload HTML renamed .pdf: rejected |
| T-04 | Key in vault/HSM, restricted signing, rotation with key_id, issuance registry | 11.1.1, 13.3.1, 13.3.3 | Forged certificate not in registry: rejected |
| T-05 | CDN/WAF, rate limit of 5 logins per minute per IP and account | 2.4.1, 6.3.1 | Staging load test: 429 beyond limit |
| T-06 | Allow-list editable fields | 8.2.3 | Send role=admin: role unchanged |
| T-07 | Random single-use token, 10 min expiry, MFA not bypassed | 6.4.3, 6.5.1, 6.5.3, 6.5.5 | Used or expired link: rejected |
| T-08 | Ed25519 verification using a validated library | 11.2.1 | Change one character: verification fails |
| T-09 | Log actor, action, record and time | 16.3.2, 16.4.2 | Reject applicant: entry exists; denied attempts logged |
| T-10 | Append-only signing log in a separate system | 16.4.2, 16.4.3 | App account cannot edit or delete entries |
| T-11 | Omit or mask sensitive data; restrict log access | 16.2.5 | Search test logs for test tokens: none |
| T-12 | 2 MB per file, per-user quota | 5.2.1, 5.2.4 | 3 MB upload: 413 |
| T-13 | Same message and similar timing for all emails | 6.3.8 | Compare known and unknown email responses |

## 5. Risk priority matrix
| Impact \ Likelihood | Low | Medium | High |
|---|---|---|---|
| Critical | T-04 | T-06 | |
| High | T-10 | T-02, T-03, T-05, T-07, T-08, T-11 | T-01 |
| Medium | T-09 | T-12 | |
| Low | | | T-13 |

P0: fix before launch (data exposure, account takeover, certificate trust).
P1: fix soon (availability and logging risks).
P2: schedule later (limited impact or lower likelihood).

## Trade-offs
- Revoking a leaked key also affects genuine certificates, so match them
  against a trusted registry and re-issue them.
- Server-side sessions add storage but allow immediate logout and revocation.
- Strict rate limits may block real users sharing one network.
