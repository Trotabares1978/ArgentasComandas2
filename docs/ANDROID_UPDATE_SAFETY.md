# Android update and local-data safety

## Release identity

The production package identity is `com.trotabares.argentascomandas`. Never change it for an in-place update. The audit/debug variant may keep its `.audit` suffix so it can be installed side-by-side; do not distribute that variant as the production updater.

Every distributed build must have a monotonically increasing `versionCode`.

## Signing is a hard prerequisite

Android accepts an update only when its signing certificate matches the certificate on the installed application (unless a supported signing-key upgrade lineage was explicitly configured). A newly generated GitHub Actions debug keystore is not a stable release key.

Before producing an update APK:
1. Obtain the signing certificate from the currently installed Argentas APK or the exact previous APK that was installed.
2. Compare its SHA-256 certificate fingerprint with the candidate release signer.
3. If the old private key is unavailable, stop. Do not tell the user to uninstall, clear app data, or install an incompatible APK. Plan a deliberate migration path instead.
4. Store the release keystore and passwords only as protected GitHub Actions secrets; never commit them or print them in logs.
5. Fail the release job if signing secrets are absent or the APK is not signed with the expected certificate.

## Local data preservation

The current WebView app persists operational data in browser local storage under the key `argentas_comandas_v2`. An in-place Android package update normally retains the app's private data directory and WebView local storage. This is not a substitute for backups.

Release requirements:
- Keep the same application ID and WebView data directory.
- Never call `localStorage.clear()`, remove the `argentas_comandas_v2` key, or replace a failed parse with an empty database without first preserving the original raw value.
- Keep the existing storage key and implement explicit, additive schema migrations.
- Before any migration, create and verify a recoverable copy of the raw local database.
- Do not uninstall the old app as part of the update procedure.
- Test an upgrade using a realistic database containing closed cash sessions, sales, orders, products, price changes, and history; verify counts and totals before and after.

## Release gate

A build is an update candidate only after all of the following pass:
- package ID equals `com.trotabares.argentascomandas`;
- versionCode is greater than the installed build's versionCode;
- signing certificate fingerprint matches the installed build;
- upgrade test preserves local database contents;
- backup/restore test succeeds;
- sync integrity tests pass.

A debug CI build with a runner-generated signing key is a test artifact, not an update-ready APK.
