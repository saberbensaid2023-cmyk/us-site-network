# Security policy

## Never commit

- Passwords, API keys, OAuth tokens, private keys or session cookies.
- Hosting, database, analytics or advertising credentials.
- Personal, customer or visitor data.
- Production environment files.

## Reporting

Do not publish exploitable vulnerabilities or secret values in public issues. Report security concerns privately to the repository owner.

## Development rules

- Use environment variables and provider-managed secret storage.
- Commit only sanitized example files such as `.env.example`.
- Review dependency and permission changes before merging.
- Keep production admin endpoints authenticated and authorized.
