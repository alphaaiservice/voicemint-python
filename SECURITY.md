# Security policy

## Reporting a vulnerability

Please **do not** open a public GitHub issue for security problems.

Report them privately through GitHub's
[private vulnerability reporting](https://github.com/alphaaiservice/voicemint-python/security/advisories/new)
for this repository. Include what you found, how to reproduce it and the
SDK version. We aim to acknowledge a report within 3 working days and to
keep you updated until it is resolved.

If you cannot use GitHub's form, email **developers@alphaaiservice.com** with the subject
"Security: voicemint-python". Do not include live secret keys in the report.

## Supported versions

Security fixes are released for the latest minor version of voicemint (PyPI).

## Keeping your API key safe

- A VoiceMint secret key (`vm_sk_live_…` / `vm_sk_test_…`) acts as your
  account. Keep it on a server: never ship it in a browser page, a mobile
  app or a public repository.
- Read it from the environment (`VOICEMINT_API_KEY`) rather than from source
  code, and give each key only the permissions it needs (`agents`, `meet`,
  `media`; read or write).
- If a key leaks, revoke it in **Settings → Developers**; it stops working
  immediately.
- For browsers and mobile apps, mint a short-lived single-use live-session
  token on your server (`live_sessions.create`) instead of sending the key.
