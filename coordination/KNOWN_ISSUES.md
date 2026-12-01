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

## Open follow-ups after P43 (2026-11-30)

- P43 migrations are reviewed drafts, never executed: no hosted or local Postgres
  was permitted while they were written. Expect a staging pass and treat the
  rollback blocks as the recovery path (`docs/P43_DATABASE_GATE.md`). The owner
  approved the four-file set on 2026-11-30 (including the private `post-media`
  migration); the apply is waiting on a credential - `SUPABASE_ACCESS_TOKEN` +
  DB password for `supabase db push`, or the Management API token used for the
  P42 apply.
- No signed-in device pass exists for P43. The debug APK was built, installed and
  started on an API 36 emulator (onboarding + sign-in gate render, no crash), but
  reaching the board editor, My posts, the moderation console or block/unblock
  needs a hosted account and creating one is an auth write under the freeze. Ask
  the owner whether a throwaway test account is permitted, or exercise it after
  the DB gate with the seeded ADMIN.
- Storage: fixed in code, pending apply. `20261126000004_p43_post_media_visibility`
  makes `post-media` private and gates signatures on `post_media_visible(name)`;
  the app (`SignedMediaUrls`) and the site (`loadMediaUrls`) both sign before
  rendering. Until that migration is applied the old public form still works -
  verified live: the signed URL with `/storage/v1` loads, the public form also
  still loads, which is exactly the gap the draft closes. Residual after apply: a
  signature already handed out stays valid for its 10-minute lifetime.
- GitHub Pages serves `site/assets/*` with a ~10-minute cache. The deploy script
  now stamps `?v=<sha>` into the HTML *and* into `app.js`'s `./util.js` import
  (`da0ed04`), so a fresh page never runs a cached helper. A reader whose open
  tab predates the deploy still needs a reload; nothing server-side can push it.
- P43 has no device or emulator run: post edit, My posts, comment replies/edits,
  the moderation console, block/unblock and the report sheet are covered by
  widget/unit tests with fakes only.
- P43 has no staff-role management UI. The first `ADMIN` row must be seeded by the
  owner once migration 3 is applied; until then every account sees the neutral
  moderation gate.
- Pre-P43 reports live in the P42 tables and are not backfilled into the unified
  queue. The backfill block in migration 3 is commented and inert; the UI states
  the gap in the report sheet and on My reports.
- `moderation_actions.actor_id` is `ON DELETE RESTRICT`, so deleting a staff auth
  user who has moderation history is refused by design.
