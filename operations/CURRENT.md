# CURRENT - live status

## Latest - P45 key migration + Telegram schema/staging (2026-12-05)

Owner asked for autonomous completion of everything that is not a physical-phone
step. Executed and pushed `47c8411` on `main` (owner identity, direct commit).

- **Modern Supabase keys.** New `_shared/supabase_keys.ts` prefers
  `SUPABASE_PUBLISHABLE_KEYS` / `SUPABASE_SECRET_KEYS`, accepts singular modern
  names and keeps the legacy pair as a documented fallback; all four functions
  fail closed. `_shared/supabase_keys_test.ts` adds 7 tests. `.env.example`
  files show placeholders only. Redeployed: `book-trip` v2, `cancel-booking` v2,
  `telegram-challenge` v1, `telegram-webhook` v1.
- **Runtime probes** with a throw-away account (created and deleted in-run):
  cancel-booking `404 NOT_FOUND`; book-trip `400 INVALID_REQUEST`;
  telegram-challenge cancel `200 {"cancelled":0}`, create
  `503 TELEGRAM_NOT_CONFIGURED`, no bearer `401`; webhook without secret
  `500 SERVER_MISCONFIGURED`. No `SERVER_MISCONFIGURED` on the resolved path.
- **Telegram migration applied** `20261120000001_telegram_phone_verification`:
  `phone_verifications` + `telegram_webhook_updates`, RLS on, anon revoked,
  authenticated read-own only (insert/update/delete revoked). Probes rows 0.
- **Ledger normalised:** added the missing `20261103000001_realtime_publication`
  row after proving the publication membership, and pointed the Telegram migration
  row at the committed version.
- **Storage:** `post-media` has 0 `storage.objects` rows, `post_attachments` 0,
  `posts` 0; nothing deleted, no SQL against `storage.objects`. The possible
  ~27 MB of raw orphan bytes are not reachable through the API.
- **Gates:** Flutter 912 pass, analyze clean, Deno 40 pass + check pass, site 23
  pass. CI on `47c8411`: run `47480147262`.
- **Signed `v1.0.0+30` published** (owner authorized): release run `47481425745`
  from `375404b`, 8 assets, universal APK SHA256 `57e0a167…5cb1ad`, versionCode
  30, same `37c67c4c…` certificate as +28/+29, `psuzlyingfmstnyfvlnj` embedded,
  no `service_role` string, installs and launches on the API 36 emulator.
  `v1.0.0+29` and earlier releases preserved.
- **Telegram bot wired.** `@railmate_bd_verify_bot` created via BotFather
  (description, `/start` command, group joining disabled); the three secrets are
  in the hosted secret store (token never printed or written to disk);
  `setWebhook` verified with `pending=0`, no last error. Live probes: webhook
  `401/401/400`, challenge create returns the `t.me` deep link, real `/start`
  taps were processed and deduped with the bot replying the correct 5-minute
  expiry message (the taps came 12 min after the challenge). No contact shared,
  so R-05 still PARTIAL and no phone number was stored.
- **Signed-in smoke on the published binary.** The installed `base.apk` on the
  emulator was pulled back and hashed to `f9961422…c257547`, i.e. byte-identical
  to the published `RailMate-BD-1.0.0-x86_64.apk`. With a throw-away account
  (created and deleted in the run) the pass covered onboarding, login, home,
  station-guide detail, the interactive Leaflet/OSM guide (tiles, marker popup,
  attribution) and the profile's `Verify with Telegram` card. Evidence:
  `docs/qa/p45/signed-in/`. This upgrades the R-10 observation from `+26` to
  `+30`; it is not the 26-item physical-phone acceptance.
- **Still owner-only:** the contact-share acceptance tap, legacy JWT key
  retirement (needs a coordinated publishable-key release first - see
  `KNOWN_ISSUES`), backup retention decision, physical phone (26 checks),
  OpenRouter live call. Leaked-password protection is Pro-plan-blocked (verified
  error), not an owner toggle.
  `docs/P45_ACCEPTANCE.md` has the detail and `docs/qa/p45/live-probes.txt` the
  raw evidence.

## Previous - P44 finish pass (2026-12-03)

Owner asked for the remaining engineering items to be finished, not redesigned:
security gaps, community/staff administration, Storage orphan work, backup
hardening, migration reconciliation, timetable coverage, evaluation data,
academic matrix re-check, signed `1.0.0+30` prep and one consolidated report.

- **Security fixed and hosted-probed.** `20261203000001` makes signed media and
  raw `post_reactions`/`post_ratings` honour block + visibility. `002` adds
  RPC-only staff administration (ADMIN `roles_manage`, capability allowlist,
  last-admin trigger, append-only audit). `004` revokes anon EXECUTE. `005`
  replaces hide table-replication with a private `hide-sync:<uid>` Broadcast
  topic and RLS on `realtime.messages`.
- **A live probe caught a real leak before release**: Realtime delivered a
  `post_hides` DELETE (unhide) to a different account because DELETE payloads
  cannot be RLS-filtered. Fixed by `005`; probe now proves same-account sync,
  other-account silence and no spoofed writes.
- **App:** Staff & roles screen (Profile, `roles_manage`), role/capability/revoke
  dialogs, audit list; hide sync via private broadcast; realtime nameless-card
  reload; empty profile card removed; self-revoke leaves the screen.
- **Emulator pass:** home, official timetable + compact cards, login, board
  menu/hide/hidden posts, staff admin grant/capability/revoke/self-revoke,
  profile. Captures in `docs/qa/p44_*.png`.
- **Gates:** Flutter 912 pass, analyze clean, format 0; site 23 pass. Version
  `1.0.0+30`; **not published** (owner authorization).
- **Docs:** `docs/P44_SECURITY_REVIEW.md`, `docs/P44_DATABASE_GATE.md`,
  `docs/P44_ACCEPTANCE.md`, `docs/P44_EVALUATION.md`.
- **Still open:** physical phone (26 checks), historical service-role JWT
  revocation (owner), ~27 MB possible Storage orphans (owner), backup schema
  retention (owner), `20261103000001_realtime_publication` ledger drift, Telegram
  migration unapplied (R-05 PARTIAL), R-24 not announced, timetable commuter/mail
  summary tables not imported (scanned source), release publication.

## Previous - P43 interaction controls + one-time data wipe (2026-12-02)

Owner instruction: delete every test/account data row once, then make sure every
object has the right controls for whoever is looking at it (author edit/delete +
edited marker, reader hide-for-me, report, block), backed by research, a written
plan and real execution. Plan/audit/evidence: `docs/P43_INTERACTION_CONTROLS.md`.

- **Wipe done.** Backup schema `backup_prewipe_20261202` first (posts 6, profiles
  13, auth users 13, storage rows 19). Then moderation rows, reactions, ratings,
  comments, reports, attachments, posts, blocks, sanctions, cleanup rows,
  bookings/seat assignments and the 19 `post-media` object rows were deleted, and
  the 12 non-admin accounts removed. Kept: the owner's `ADMIN` account and all
  demo timetable data. Verified: users 1, profiles 1, usernames 1, posts 0,
  attachments 0, comments 0, reactions 0, ratings 0, reports 0, bookings 0,
  `post-media` rows 0, staff 1, trips 1994, stations 24, seats 79 640.
- **New migration applied** `20261202000001_p43_post_hides` via MCP
  `apply_migration` (`p43_post_hides`), history normalised to the repo prefix:
  `post_hides` (own-row RLS, cascade), `is_post_hidden(uuid)`, a `posts_read`
  replacement that excludes a hidden post **for that reader only**, and
  `my_hidden_posts()` (authenticated only) as the undo surface.
- **Probes green:** hide -> 0 rows for the hider, `is_post_hidden` true,
  `my_hidden_posts()` returns the row with body/author/hidden_at, unhide -> 1,
  anon still sees the post while the owner hides it. Probe rows cleaned.
- **App:** one `Post actions` overflow menu per card. Author sees Edit/Delete;
  every other reader sees Hide (with Undo snackbar), Report and Block (confirmed).
  Share/Copy link stay as buttons. Permalink gets the same menu, refreshes after
  an edit and pops after delete/hide/block. Profile gains **Hidden posts**
  (`HiddenPostsScreen`, per-row Unhide). New seams: `hideBoardPost`,
  `unhideBoardPost`, `fetchHiddenPosts`, `PostFeedState.removePost`.
- **Tests:** `test/board/post_menu_controls_test.dart` (10) + full suite **899 pass**, analyze clean, format 0 changed.
- **Open:** signed-in device pass; 27 MB of `post-media` bytes may be orphaned
  (private bucket, no row references them, no service key here); no release,
  `v1.0.0+29` preserved.

## Previous - P43 database gate APPLIED 2026-12-01 (hosted Supabase)

PRODUCTION DATABASE NO LONGER FROZEN; the P43 set is live on `psuzlyingfmstnyfvlnj`.
Owner approved the four migrations on 2026-11-30 and asked for the documented
Supabase route (hosted MCP server + official agent skills) instead of a PAT/DB
password. `opencode mcp auth supabase` (OAuth) succeeded on 2026-12-01; the MCP
server is configured project-scoped in `.opencode/opencode.jsonc`
(`?project_ref=psuzlyingfmstnyfvlnj`), and the official `supabase` +
`supabase-postgres-best-practices` skills are vendored in `.agents/skills/`
(pinned by `skills-lock.json`, MIT).

Applied through MCP `apply_migration`, one file at a time, objects verified after
each; remote history now reads `20261126000001`-`20261126000006` and matches the
repo:

- `…000001` comments threading, `…000002` post editing + cleanup queue,
  `…000003` moderation console, `…000004` private `post-media` + signed URLs.
- `…000005` **fix-up**: `is_blocked(a,b)` is now symmetric. The v1 predicate only
  matched the stored row, so A blocking B hid A from B but not B from A. Verified
  in both directions; cross-commenting now returns 42501.
- `…000006` **fix-up**: revoke anon `EXECUTE` on the 12 member/staff RPCs.
  Supabase default privileges had granted anon EXECUTE on all 18 P43 functions;
  the internal `auth.uid()` guards were holding, but the grant surface
  contradicted the gate document. anon keeps exactly `is_staff`, `is_blocked`,
  `my_staff_identity`, `post_media_visible`.

Before any apply, all four files were executed in full inside a `begin … rollback`
transaction against the live schema with a `DO` block asserting the end state.
The first rehearsal failed: `is_suspended()` was declared before the
`user_sanctions` table it reads (a `language sql` body is validated at creation),
`42P01`. Fixed by moving the helper under its table; the broken order was never
applied. No PITR snapshot was taken — the rehearsal plus per-file transactions are
the compensating control, and this is recorded in the gate doc rather than
glossed over.

Verified after apply: anon still sees 6 posts / 4 comments / 10 attachments /
13 cards / 6 stats; author edits stamp `edited_at`; another author's post update
affects 0 rows; a member setting `visibility` gets `VISIBILITY_STAFF_ONLY`;
`submit_report` returns case + report ids; non-staff queue calls are FORBIDDEN;
`/object/public/post-media/...` now returns 400 while single and batch
`/object/sign/post-media` return URLs that load (645 019 bytes on the probe).

Still open: the signed-in device pass and a release decision. Pre-existing history
drift, not from P43: `20261103000001_realtime_publication` has no history row
although its effect exists; `20261120000001_telegram_phone_verification` was never
applied and has no tables.

The first `ADMIN` row was seeded on the owner's instruction:
`sanjidamahi2005@gmail.com` (`6a9f953e-…`). Verified with that account's claims -
`my_staff_identity()` returns `{role: ADMIN}`, `is_staff('moderation.queue')` is
true, `moderation_queue()` returns its envelope instead of FORBIDDEN. One row, so
deleting it restores the neutral card.

### Polish pass, first slice (2026-12-01/02) - `164928e`, `c13f22e`, `3b543b4`

Captured the deployed site (1000 px, 390 px, 360 px) and the emulator up to the
sign-in gate, measured, and fixed only what the numbers showed
(`docs/P43_POLISH.md`):

- Portrait media was unclamped. A 480x856 clip laid out 711x1269 and a 1080x1920
  clip 711x1265 on a 1000 px viewport, taller than the screen. Site now caps at
  `min(62vh, 440px)` with `contain` (measured 434); the app caps at
  `kBoardMediaMaxHeight = 420 dp` for both images and uploaded video, proven by a
  new layout test (1080x1920 at 360 dp -> 360x420, was 640; 16:9 stays 202.5).
- The timetable was 27 061 px of cards for 126 services, with two chips that never
  differ repeated on every card plus a per-card source line, and the banner
  duplicating the page header's notice. Now three lines per card and one meta line
  carrying only per-service facts and provenance: 27 061 -> 14 543 px, cards
  197 -> 101 px, verified live after deploy.
- The click-to-load embed was a blank teal rectangle; it now has a play glyph,
  label and "loads only when you press play" note in the same 16:9 frame.
- **Process defect found:** the first attempt edited `site/assets/styles.css`,
  which is a build artifact - the Pages workflow recompiles it from
  `styles.scss`, so the deploy shipped the old rules while the local copy looked
  fixed. Rules moved into the Sass source and `assets/styles_parity.test.mjs` now
  compiles the Sass and fails CI when the committed CSS drifts.

Deliberately not changed (measured, recorded in the polish doc): the app timetable
card still uses the old chip layout, the welcome screen's empty middle and the
teal strip under its sheet, 26 px secondary links (passes WCAG 2.5.8), and the
test-account spam attachment on the public board (a moderation action, not a
code defect).


The deployed site was then loaded in the paired browser with the bucket already
private: 3 `<img>` elements, all `/storage/v1/object/sign/post-media/...`, all
loaded (640/1080/1080 px), 0 broken - the browser-level check the API probes
could not cover.

## Previous - P43 official timetable + community completion, started 2026-11-25

CODE COMPLETE, AWAITING OWNER DATABASE GATE; PRODUCTION DATABASE FROZEN.
The revised P43 handoff asks for a coherent UI, a source-backed official timetable, a completed Journey Board
(post edit/delete, comment replies/edit/delete/report, blocks, report receipts)
and a real staff moderation console, with Norfold used only as reference and no
hosted database change until the owner approves the gate.

Baseline: app `f058afc`, docs `3b3812b`; release `v1.0.0+29` preserved.

Done and pushed on `main` (owner identity, direct commits):
- `bf3f347` official timetable mode: both Bangladesh Railway PDFs hashed, 130
  intercity rows transcribed with page+serial provenance, 4 ambiguous printed
  rows excluded, coverage gaps recorded, Dart models/repository/query/list/
  detail/station screens, home entry card, 21 new Flutter tests.
- `0e8c495` public `timetable.html` with a pure filter module (10 new Node
  tests) reading `site/data/official-timetable.json`.
- `bd00b49` `docs/P43_PLAN.md` + deployed-page screenshot.
- `f667516` Journey Board completion + moderation console + three draft
  migrations (not applied). `aa7ca6c` gives comments the same public author
  names the post cards use. 867-test suite green.

Data honesty: the Eastern PDF is a scan and the Western text layer extracts as
legacy-font mojibake, so rows were read from the rendered page images. Only
origin/destination, published times, weekly off day and provenance are stored;
intermediate stops, fare, platform and frequency are never inferred. The
mail/express and commuter tables (Eastern pages 3–8, Western pages 2–15) are
explicitly not imported yet and the manifest/UI say so.

`f667516` completes the Journey Board: author post edit (body + ordered
attachments, server-stamped `edited_at`), delete with a retryable Storage
cleanup queue, My posts, one-level comment replies/edit/delete/report, and a
staff moderation console (capability-gated queue, case, dismiss/hide/restore/
remove/warn/suspend, append-only audit, one-way blocks, reporter receipts,
neutral gate). Reports from posts, comments and profiles file into one queue via
`submit_report`.

Three additive draft migrations are committed and **NOT applied**:
`20261126000001_p43_comments_threading.sql`,
`20261126000002_p43_post_editing.sql`,
`20261126000003_p43_moderation_console.sql`. `docs/P43_DATABASE_GATE.md` is the
owner packet (object inventory, data impact, rollback, recovery point,
post-apply checks, first-ADMIN seed). Every SQL function sets
`search_path to ''`; the queue tables are RPC-only; `moderation_actions` is
append-only by revoke + trigger; there is no permanent ban.

Live verification of the media change (deployed site, Chrome):
6 cards; every `img` uses `/storage/v1/object/sign/post-media/...` and none uses
`/object/public/...`; the above-the-fold feed image and all three image-bearing
permalinks load (`naturalWidth > 0`); the anon key signs all 9 object paths.
The public form **also** still loads - proof the leak exists until migration 4
lands. `da0ed04` also fixed a deploy-cache trap: the Pages stamp covered the HTML
but not `app.js`'s `./util.js` import, so a fresh `app.js` could run a cached
`util.js`.

Verified locally: `dart analyze lib` clean, `dart format lib test` 0 changed,
`flutter test` 882 pass (fakes only), `npm test` 21 pass, `npm run build:css` OK.
GitHub "Flutter CI - main only" is green on `2fac961`, `aa7ca6c`, `5312787`,
`66f1644` (the earlier format failures are fixed); Pages deploy succeeded.

Owner decision 2026-11-30: fix the hidden-post Storage gap now. `a0c7511`
makes `post-media` private (migration 4, `public.post_media_visible(name)`, a
visibility-gated SELECT policy, indexed lookup, rollback that restores the flag)
and moves both clients to short-lived signed URLs: app `SignedMediaUrls`
(batch signatures per page, 9-minute reuse, single-flight) and site
`loadMediaUrls` (unresolved tiles degrade to text). `3709933` puts the site's
signed URLs on the canonical `/storage/v1` path. Verified live on the deployed
site: signing with the anon key returns rows for all 9 object paths, the
`/storage/v1/object/sign/...` form loads, and the `/object/public/...` form still
loads - i.e. the leak is real and only migration 4 closes it.

Device evidence is launch-only: `flutter build apk --debug` with
`--dart-define` URL + anon key, installed on an API 36 emulator, starts and
renders the first-run onboarding and the Log In / Create Account gate without
crashing. The signed-in P43 surfaces were not exercised on device - that needs a
hosted test account and creating one is an auth write under the freeze.

Still open: owner database gate, first ADMIN seed, signed-in device pass, UI
polish captures, the
Storage URL limitation (hiding a post does not revoke an already-known object
URL), the P42 report backfill decision, and the release candidate. `v1.0.0+29`
is preserved; no hosted DDL/DML/Storage/auth/secret change happened in P43.

## P42 — social web publication, 2026-11-24/25

PUBLIC WEB P42 PUBLISHED; HOSTED SCHEMA APPLIED; SIGNED +29 PUBLISHED AND
VERIFIED. The owner asked for a genuinely working academic social prototype: a
live public site backed by Supabase, real cross-account posts with permanent
links, multi-format attachments in Storage, public author identity, preserved
comments/likes/dislikes/ratings and reporting, verified with two independent
accounts.

Published on `main` (owner identity `sa-mahi12`, direct commits, no branch or
PR): `c8565cd` the P42 feature (55 files), then `96754ab` avatar initials,
`02273bb` no feed rebuild during video playback, `ad64f65` deploy-time asset
cache stamping, `84dd332` deployed-page evidence docs, `140d14c` `1 post`
inflection, `c556e5d` public-profile screenshot, `057909d` release evidence.
`.serena/` left untracked.

Hosted project `psuzlyingfmstnyfvlnj` received migration
`20261124000001_p42_social_web.sql` through the Management API on 2026-11-24
(HTTP 201, recorded in `supabase_migrations.schema_migrations`): typed
`post_attachments` with CHECK constraints (kind, https-only links, owner-folder
paths, 25 MiB, ten rows per post, owner must own the post), the
`public_profile_cards` and `public_post_stats` views, `post_reports` /
`user_reports` (one per reporter, no self-report, reporter-only read), board
rate-limit triggers, `post_attachments` added to the realtime publication, and
an explicit size/MIME allowlist on `post-media`.

Gates at the published tree: `flutter analyze` clean, `dart format` 229/0,
**675 Flutter tests** pass (639 pre-P42 + 36 new), 10 site `node --test` pass,
`npm run build:css` clean. Flutter CI success on the pushed SHAs (e.g.
`45451672940` at c8565cd, `45451935841` at 96754ab). Two CI/deploy failures were
real and fixed, not re-run: the site unit test caught `initialsFor('P42 Amina
(demo)')` returning `PD`, and the workflow token could not create the Pages
site ("Resource not accessible by integration") so the owner identity enabled
it with `gh api -X POST repos/…/pages`.

Live site: https://sa-mahi12.github.io/RailMate-BD/ (deploy-pages runs
`45452161331`, `45452629320`, `45453214538`, `45454328891`, success). Verified in
real Chrome, not by test alone: the feed shows three real posts with images,
an HTML5 video player, a PDF card, a click-to-load YouTube button and a link
card; `post.html?id=…` shows the post, `Comments (1)` by the second account and
`1 like / 5.0 ★ (1) / 1 comment`; `profile.html?id=…` shows
`P42 Amina (demo) · @p42_amina_7s16e9 · Joined Nov 24 · 1 post`; the uploaded
WebM was measured playing (`paused=false`, 848x480) and still playing 37.7 s
later across a refresh boundary. Screenshots and measurements are in
`docs/qa/p42/`.

Cross-account evidence (real REST/Storage, two throw-away demo accounts, never
the owner's two accounts) run `mwv0r1ce33dd`, 22 checks: A publishes a post with
image + video + PDF + YouTube link + plain link; an anonymous reader and B see
all five; B comments/likes/rates; public stats show it; B's cross-account delete
removes nothing; B's report is stored and hidden from A; a non-HTTPS link, a
foreign owned attachment, a foreign storage path and a self-report are rejected;
a repeat report updates in place; a client-supplied `created_at` is replaced by
the server clock. `docs/qa/p42/cross-account-evidence.json`.

An independent read-only review of the live schema and client code found **no
Critical** issue and one Important one: `storage_path` only had to *look* like
`<uuid>/…`, so a user could point their own attachment row at another user's
object. Fixed in `20261125000001_p42_hardening.sql` (prefix must equal
`owner_id`), which also applies the ten-attachment cap on UPDATE, stamps
`posts`/`post_comments.created_at` from the server clock, adds own-row report
UPDATE policies and blocks self-reporting a post.
`20261125000002_p42_report_upsert.sql` resolves a repeat report inside the
database, because the shipped `+29` client upserts without naming the conflict
target (PostgREST answered 409). Both migrations are applied to the hosted
project and recorded in `supabase_migrations.schema_migrations`; the 22-check run
passes after them.

Accepted follow-ups that need a Dart change (therefore the next app release, not
this packet): the link parser accepts `http://` (ids are still uuid-validated, no
open redirect), `attachments_read` is `using (true)` and must be revisited if
post moderation is ever added, and a pre-existing recovery-link double-handling
path in the auth gate predates P42. No Android device run of the composer,
attachment renderers or the deep links was performed — those are unit-tested
only.

Signed `v1.0.0+29` published by release run `45453959869` from `84dd332` with
eight assets; the universal APK SHA256 `e2d67d17…e608eac6` matches the GitHub
asset digest and `SHA256SUMS.txt`, `aapt2 dump badging` reports `versionCode 29`,
`versionName 1.0.0`, `bd.railmate.railmate_bd`, `apksigner verify
--min-sdk-version 24` exits 0 with the same release certificate as `+28`
(`37c67c4c…`), and the extracted `libapp.so` contains the P42 symbols
`post_attachments`, `public_profile_cards` and `post_reports`. `v1.0.0+28` and
its eight assets are unchanged.

## P41 — publication, 2026-11-23 (previous)

PUBLICATION EXECUTED (source); DOCS AND ARTIFACT GATES IN PROGRESS. The owner
authorized controlled publication on 2026-11-21; execution happened 2026-11-23.
Exactly the 18 reviewed app paths were staged and committed as
`a3d2c305dc0a96bd952abffd8eaec3349be87f5b` on `main` by the owner identity
`sa-mahi12`, then pushed; generated `.flutter-plugins-dependencies` and
`.serena/` were left unstaged. Source CI run `45212454835` succeeded on that
SHA. Committed-HEAD local reruns, all exit0: Flutter 639 tests, Deno 33
(29 mocked updates + 4 actual-handler), Node 11, `dart format` 214 files/0
changed, `deno fmt` 4 files, `flutter analyze` no issues. Final-tree Gitleaks
8.30.1 rescans after the last privacy redactions found 0 leaks in both trees.

Signed `v1.0.0+28` (run `45213896700`, success) published from `a3d2c30` with
eight assets whose sizes and SHA256 values match the GitHub API digests and the
published checksums; every APK verifies with the historical v2 signing
certificate, `versionCode` is 4028 and all APKs/AAB bundle `map-provider.js`
byte-identical to the committed blob. `v1.0.0+27` kept its release id and asset
digests. On an Android 15 x86_64 AVD the signed APK installs, launches and
reaches the login gate; the Station Guide needs an authenticated session, so
`+28` map rendering is NOT observed and no physical-phone claim is made. The
nine documentation paths are committed in this pass. No hosted
migration, deployment, credential rotation, provider call, visibility change or
device action was performed. Owner gates (Telegram deployment/teacher
acceptance, Google secure origin, live BYOK, physical-phone smoke test, urgent
legacy-credential retirement) remain open.

## P41 preparation — 2026-11-21 (superseded by the 2026-11-23 entry)

PUBLICATION AUTHORIZED / PREPARING: owner approved controlled source/docs
publication and signed +28. All 18 app and nine documentation original changes
reviewed; publication copies redact private account/machine/session details.
Current-tree Gitleaks0 in both; app history has two JWT findings, including
service-role; internal history Gitleaks0 does not prove no personal data.
No new commit, CI, release or runtime result is yet claimed. Source version
targets 1.0.0+28; the local-corrective snapshot below is historical preparation.

LOCAL CORRECTIVE PATCH, NOT CLOSED: +27 is the defective original; missing map
provider asset and reviewed Telegram account/lifecycle/retry defects repaired
against8df1654 in uncommitted files. Full639 Flutter/Deno29+4 mocked/Node11,
format214/0/analyzer clean exit0. Final reviewer safe-as-LOCAL-PATCH (no
Critical/Important), Minor restore-test fixture corrected; local post-pass
validation passed. Publication is authorized, but no corrected CI/build/release
or hosted/device/provider proof. Owner
gates remain below. The following630/21 snapshot is historical pre-fix evidence.

Code and documentation use the existing adjacent checkouts; machine paths are withheld.
Runtime source 8df1654 published as signed v1.0.0+27; CI 44871742168 and release
44871752519 succeeded. Fresh 630 Flutter / 21 mocked-update / 11 Node tests
passed, format/analyze exit 0. Downloaded APK hash/signature/version verified;
no connected device, +27 install/runtime not verified. Telegram migration and
functions staged/not deployed; R-05 alternative acceptance pending, R-10
Google deviation, R-23 live BYOK and physical-phone pending. Urgent owner task:
verify/revoke historical exposed service-role credential using the corrected
runbook. No privileged hosted action/rotation/visibility change was performed.
Authority for current detail: coordination/P41_FINAL_CLOSURE_2026-11-21.md,
coordination/V4_CURRENT.md and governance/REQUIREMENTS_MATRIX.md.

## Historical preparation snapshot (superseded)

Date: 2026-09-25 (package preparation only)
State: PREPARED / NOT EXECUTED
Code repo URL: UNKNOWN until verified by `gh repo view`.
Docs repo URL: UNKNOWN until verified by `gh repo view`.
Supabase project ref: NOT CREATED/NOT VERIFIED.
OpenCode version, model roster and AgentRouter provider: NOT TESTED on owner's machine.
GitHub Actions: NOT RUN.
Flutter app: NOT CREATED.
APK/device: NOT TESTED.
Live OpenRouter call: NOT TESTED.
Phone SMS verification: BLOCKED until SMS provider and budget approved.
Next action: read setup/SETUP_SEQUENCE.md, run read-only preflight, confirm owner GitHub identity, create two private repos, record outputs.
