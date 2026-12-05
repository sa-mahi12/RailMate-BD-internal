# KNOWN_ISSUES.md (2026-09-27)
- gh MISSING → remote creation + auth verification blocked.
- flutter/dart MISSING → skeleton/analyze/test/build blocked; CI file present but not run.
- Android SDK/adb MISSING → device verification blocked (Samsung USB device seen, unconfirmed).
- Supabase project UNKNOWN → hosted decision + billing/SMS gate pending.
- AgentRouter route UNPROVEN → need tiny non-project request proof (Prompt 2).
- AGENTS.md references ../RailMate-BD-internal hyphen path; actual locals are D:\RailMateBD(-internal) — mapped, no extra folders.

## Open follow-ups after P42 (2026-11-25)

- Auth recovery link: `AppGate` handles a recovery deep link on both cold start
  and the warm stream without the by-code guard that signup verification uses,
  so a single tap can attempt the single-use PKCE exchange twice and leave the
  just-reset user on the fallback screen. Pre-dates P42; needs a Dart change and
  therefore the next app release. Reported by the P42 read-only reviewer.
- `post_links.dart` `parsePostLink`/`parseProfileLink` accept `http://` as well as
  `https://`. Every accepted id is still uuid-validated and only the fixed
  sa-mahi12.github.io host is allowed, so there is no open redirect; tighten it
  in the same release.
- `post_attachments` RLS `attachments_read` is `using (true)`, which is correct
  while every post is public. If post moderation/hiding is ever added, the read
  policy must follow the post's visibility or attachment metadata leaks for
  hidden posts.
- P42 device gap: the composer, the per-kind attachment renderers and the
  `railmatebd://post|profile` deep links are unit-tested and observed through the
  hosted API, but no phone or emulator run of those screens was performed.

## Open follow-ups after P43 (2026-12-01)

- P43 migrations are **applied** (1-6). They were never executed before
  2026-12-01, so the first run was done as a full `begin … rollback` rehearsal
  against the live schema, which caught an ordering defect (`is_suspended()`
  declared before `user_sanctions`) that would have aborted the whole moderation
  migration. The post-apply checks then caught a real behaviour bug: block
  visibility was one-way (A blocking B hid A from B, not B from A). Fixed forward
  by `20261126000005` and re-verified in both directions. No PITR snapshot was
  taken; that is recorded in `docs/P43_DATABASE_GATE.md` §5 rather than assumed.
- ~~First `ADMIN` row is **not seeded**~~ — **resolved 2026-12-01**: seeded for
  `sanjidamahi2005@gmail.com` (`6a9f953e-…`), verified with that account's claims.
- No signed-in device pass exists for P43. The debug APK was built, installed and
  started on an API 36 emulator (onboarding + sign-in gate render, no crash), and
  every signed-in check after the apply ran as SQL with `request.jwt.claims`, not
  through the app. Reaching the board editor, My posts, the console or
  block/unblock needs a hosted account, which is an auth write.
- Storage: **applied**. `post-media` is private; `/object/public/post-media/...`
  returns 400 for the anon key, single and batch `/object/sign/post-media`
  requests return URLs that load. Residual: a signature already handed out stays
  valid for its own 10 minutes. A browser-level feed check after the flip is still
  missing (the paired browser was offline), so the site path is proven at API
  level only.
- Pre-existing migration-history drift, not caused by P43:
  `20261103000001_realtime_publication` has no remote history row although the
  publication does contain the board tables, and
  `20261120000001_telegram_phone_verification` is in the repo but was never
  applied (no Telegram tables exist). `supabase db push` would try to apply the
  Telegram file, so keep using explicit per-file applies until that is
  reconciled.
- P43's signed-in surfaces - post edit, My posts, comment replies/edits, the
  moderation console, block/unblock and the report sheet - are covered by
  widget/unit tests with fakes, plus SQL probes run with `request.jwt.claims`
  against the live schema. No app-level signed-in run exists.
- GitHub Pages serves `site/assets/*` with a ~10-minute cache. The deploy script
  now stamps `?v=<sha>` into the HTML *and* into `app.js`'s `./util.js` import
  (`da0ed04`), so a fresh page never runs a cached helper. A reader whose open
  tab predates the deploy still needs a reload; nothing server-side can push it.
  `styles.css` is **not** stamped, so a returning browser can render the previous
  stylesheet for up to ~10 minutes - the polish re-measure on 2026-12-02 needed an
  `ignoreCache` reload to see the new rules.
- `site/assets/styles.css` is a **build artifact** compiled from `styles.scss` by
  the Pages workflow. Editing the CSS alone ships nothing: the first polish
  attempt did exactly that and the deploy served the old rules while the local
  copy looked fixed. `assets/styles_parity.test.mjs` now compiles the Sass and
  fails `npm test` when the committed CSS drifts, and `npm test` runs before
  `build:css`.
- P43 has no staff-role management UI. The first `ADMIN` row was seeded for the
  owner on 2026-12-01 (`sanjidamahi2005@gmail.com`); further roles still need SQL.
- Pre-P43 reports live in the P42 tables and are not backfilled into the unified
  queue. The backfill block in migration 3 is commented and inert; the UI states
  the gap in the report sheet and on My reports.
- `moderation_actions.actor_id` is `ON DELETE RESTRICT`, so deleting a staff auth
  user who has moderation history is refused by design.

## Open follow-ups after the 2026-12-02 wipe + interaction controls

- **Signed-in device pass still absent.** The new card menu (author vs reader),
  hide + Undo, block confirmation and Profile → Hidden posts are covered by
  widget tests and hosted SQL probes only. The emulator is parked on the sign-in
  gate; no credentials are held in this session.
- **`post-media` bytes may be orphaned.** The wipe deleted the 19 storage object
  rows, but the Storage API needs a service key that this session does not hold,
  so the underlying ~27 MB was not confirmed deleted. The bucket is private and
  no row references those paths; treat as unreachable, not as cleaned.
- **Per-comment hide does not exist** (deliberate). Reply threads would desync
  and leave orphaned "replying to …" rows; readers get report + block author,
  and hiding the post hides its thread. Recorded in
  `docs/P43_INTERACTION_CONTROLS.md` §1.
- ~~**Hide is not pushed to the account's other devices.**~~ **Resolved in P44
  (2026-12-03).** Table replication was tried and rejected: Realtime cannot
  RLS-filter DELETE payloads, and a live probe showed another account receiving
  an unhide event. The app now uses a private `hide-sync:<uid>` Broadcast topic
  with RLS on `realtime.messages`; the database remains the source of truth.
- **`attachments_read` is still `using (true)`.** Hiding is per-reader and a
  moderation-hidden post is excluded from `posts`, so no third-party attachment
  metadata leak is introduced by this pass, but the P42 note stands: if
  moderation ever hides posts from everyone, attachment reads must follow post
  visibility.
- **`my_hidden_posts()` returns the body.** That is intentional (it is the undo
  surface and the caller already saw the post), but it means the RPC is a
  personal-content read and must stay authenticated-only.

## Open follow-ups after P45 (2026-12-05)

- Telegram: schema applied, both functions deployed from `47c8411`, bot
  `@railmate_bd_verify_bot` created, three secrets stored and the webhook
  verified (`pending=0`). Only the consent tap that shares a personal number is
  untested; R-05 stays PARTIAL.
- Legacy JWT keys (anon + service_role) are still **live and in use**, not
  merely "not revoked". Dashboard -> Settings -> API keys offers a single
  project-wide `Disable JWT-based API keys` button, but `vars.SUPABASE_ANON_KEY`
  still holds the legacy anon JWT: the deployed Pages `assets/config.js` ships
  it, and the signed `+30` universal APK carries both key forms while
  `AppConfig` reads the `SUPABASE_ANON_KEY` define first. Disabling today would
  break the live site and the published app. Retirement needs a coordinated
  change: point the site and a new release at the publishable key, ship it, then
  disable. Owner decision, not a P45 action. The four functions already prefer
  the modern dictionaries, so they are not the blocker.
- ~27 MB of possible `post-media` bytes are still unreachable through the
  Storage API because no `storage.objects` row exists. Reclaiming them is a
  project-level storage action; nothing can be deleted safely from SQL.
- `backup_prewipe_20261202` is retained; dropping needs explicit authorization.
- `20261103000001_realtime_publication` ledger row was added after proving the
  publication membership; the Telegram migration row now points at the committed
  version. No effect was reapplied.
- Timetable coverage remains 126 services (scanned commuter/mail tables).
- Physical-phone acceptance remains open (26 checks).
- Release `v1.0.0+30` is published (run 47481425745 from `375404b`); +29 preserved.
- Supabase advisor still reports `auth_leaked_password_protection` off and the
  two intentional SECURITY DEFINER public views. Verified 2026-12-05: the
  dashboard toggle exists under Auth -> Providers -> Email, but saving it fails
  with *"Configuring leaked password protection via HaveIBeenPwned.org is
  available on Pro Plans and up"*. So it is plan-blocked, not merely unpressed;
  nothing was changed (the switch was reverted, state confirmed `false`). Do not
  claim it can be enabled on this plan.
- Captcha protection was inspected and left **off** (state re-verified after the
  attempt); no auth setting was persisted by the P45 run.

## Open follow-ups after P44 (2026-12-03)

- Historical service-role JWT is still **not proven revoked**. A clean tree and
  a passing secret scan do not retire it; the owner must execute
  `docs/security/credential-rotation-runbook.md` and observe rejection.
- ~27 MB of `post-media` bytes may still be orphaned (no service key here). The
  owner procedure is in `docs/P44_SECURITY_REVIEW.md` §3; no object was deleted.
- `backup_prewipe_20261202` is retained and is not exposed through the Data API.
  Dropping it needs separate authorization.
- `20261103000001_realtime_publication` has an effect but no history row.
  P44 deliberately did not invent a ledger entry; reconciliation is an owner
  decision.
- `20261120000001_telegram_phone_verification` remains unapplied; R-05 stays
  PARTIAL and must not be marked applied to tidy the ledger.
- Timetable coverage remains 126 services. The two commuter/mail summary
  sections are scanned pages with no text layer; transcribing them row by row
  needs a verified human/OCR pass. No row may be invented.
- Physical-phone acceptance remains open (26 checks). P44 evidence is emulator
  only.
- Release `1.0.0+30` is versioned but unpublished; publishing is owner-gated.
