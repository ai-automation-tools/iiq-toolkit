# Security Policy

IIQ Toolkit reads data that describes who can access what across an organization: identities,
accounts, entitlements, roles, certifications. It is built to read that data without writing
anything back to IdentityIQ and without sending it anywhere, so we take reports about it
seriously.

Run it only against IdentityIQ instances and exports you own or are authorized to review. The
README's [Responsible use](README.md#%EF%B8%8F-responsible-use) section says what that means.

## Reporting a vulnerability

**Please don't open a public issue for a security vulnerability.**

Report it privately through GitHub:

1. Go to the repository's **Security** tab, then **Report a vulnerability** (GitHub Private
   Vulnerability Reporting).
2. Describe the issue, its impact, and the steps to reproduce it. A proof of concept helps.

We aim to acknowledge a report within a few days and keep you posted while we fix it. Please
give us reasonable time to ship a fix before you disclose it.

## Scope

The CLI runs on your machine and the demo runs in your browser tab. There's no hosted service,
no account and no telemetry. The surfaces that matter most:

- **A write to IdentityIQ.** Every tool is read-only. A code path that sends anything other
  than a read (`GET`) to IdentityIQ, or that runs a task, workflow, rule or provisioning plan,
  is a vulnerability. Tools that suggest a fix print it as a draft for a human to review.
- **Credentials.** Credentials come from the environment or a gitignored `.env`, never from a
  command-line flag or a config file in the repo. A credential in any output, log line or
  error message is a bug.
- **Network.** Only tools run with `--source rest` talk to the network, and only to the
  `IIQ_BASE_URL` you set. The demo page makes no network calls after it loads; a code path
  that uploads a file you opened is in scope.
- **Hostile input.** Exports are parsed, never evaluated. XML is parsed with entity
  expansion refused. A malformed or oversized file must produce an error, not a crash that
  leaks file contents or a hang.

### Not vulnerabilities (by design)

- A clean result doesn't mean an IdentityIQ instance is healthy. Each tool checks what its
  README row says and nothing more.
- A missing check is a feature request. Open an issue.

## Supported versions

IIQ Toolkit is pre-1.0. Fixes land on the latest `main`.

## Test fixtures

Every identity, account, application and owner in this repo's tests, fixtures and demo is
fictional (`example.com` addresses, made-up names). Never commit a real export, a token, a
`.env` file or a local path. A full-history secret scan (`gitleaks git . --log-opts=--all`)
came back clean on 2026-12-03.
