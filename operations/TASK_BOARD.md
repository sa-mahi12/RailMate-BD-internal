# Task board - coordinator updates this each pass

## Latest - P45 key migration + Telegram staging (2026-12-05)

| Task | State | Evidence / next gate |
|---|---|---|
| Modern Supabase keys in Edge Functions | **DEPLOYED + PROBED** | `47c8411`; shared resolver prefers publishable/secret dictionaries; `book-trip` v2, `cancel-booking` v2, `telegram-challenge` v1, `telegram-webhook` v1; live probes 400/404/405/503/401 |
| Telegram phone-verification schema | **APPLIED + PROBED** | `20261120000001`; RLS on, anon revoked, authenticated read-own only, DML revoked; 0 probe rows |
| Migration ledger | **NORMALISED** | `20261103000001` row added after proving publication membership; Telegram row pointed at committed version |
| Storage orphan check | **INSPECTED, NOTHING DELETED** | 0 `storage.objects`, 0 attachments, 0 posts; raw bytes not reachable via API |
| Telegram bot + webhook + live contact | **BOT WIRED (CONSENT LEFT)** | `@railmate_bd_verify_bot`, 3 secrets, `setWebhook` ok (`pending=0`); `/start` processed once; contact-share tap not performed; R-05 PARTIAL |
| Tests | **PASS** | Flutter 912, Deno 40, site 23, analyze clean; CI 47480147262 success |
| +30 launch | **EMULATOR LAUNCH OK** | `versionCode=30`; `docs/qa/p45/emulator-launch.png` |
| Signed `v1.0.0+30` | **PUBLISHED** | Run 47481425745 from `375404b`; 8 assets; universal SHA256 `57e0a167…`; cert `37c67c4c…`; +29 preserved |
| Phone pass | **OPEN** | 26 checks in `docs/qa/physical-device-checklist.md` |

## Previous - P44 finish pass (2026-12-03)

| Task | State | Evidence / next gate |
|---|---|---|
| Visibility hardening (media, reactions, ratings) | **APPLIED + PROBED** | `20261203000001`; hidden/blocked callers get 0 media, 0 reaction and 0 rating rows; anon keeps visible public media by design |
| Staff administration | **APPLIED + PROBED + EMULATOR** | `002` RPCs, `004` anon revoke; list/search/grant/revoke/capability/audit on emulator; error codes verified; owner remains sole ADMIN |
| Hide sync | **FIXED + PROBED** | `003` superseded; `005` private `hide-sync:<uid>` topic; same account syncs, other account sees nothing and cannot write |
| Board/profile polish | **DONE** | Realtime nameless-card reload; empty profile card removed; ADMIN chip neutral; self-revoke exits cleanly |
| Tests | **PASS** | Flutter 912, staff admin 13, site 23; analyze clean; format 0 |
| Emulator pass | **DONE** | Home, timetable, login, board menu/hide/hidden, staff admin, profile; `docs/qa/p44_*.png` |
| Release prep | **VERSIONED, NOT PUBLISHED** | `1.0.0+30`; owner authorization required for `release.yml` |
| Phone pass | **OPEN** | 26 checks in `docs/qa/physical-device-checklist.md` |

## Previous - P43 interaction controls + data wipe (2026-12-02)

Owner asked for a one-time wipe of all test/account data and proper per-actor
controls on every object, with research and a written plan. Plan/audit:
`docs/P43_INTERACTION_CONTROLS.md`; apply record: `docs/P43_DATABASE_GATE.md` §10.

| Task | State | Evidence / next gate |
|---|---|---|
| Data wipe (keep owner `ADMIN` + timetable) | **DONE 2026-12-02** | Backup schema `backup_prewipe_20261202` first; verified users 1 / posts 0 / comments 0 / reactions 0 / ratings 0 / reports 0 / bookings 0 / `post-media` rows 0; trips 1994, stations 24, seats 79 640 kept |
| Per-reader hide (`post_hides`) | **APPLIED + PROBED** | `20261202000001_p43_post_hides`: own-row RLS, `is_post_hidden()`, `posts_read` excludes hidden rows per reader, `my_hidden_posts()`; hide -> 0 / unhide -> 1 / anon unaffected |
| Card menu per audience | **DONE** | `Post actions`: author Edit/Delete; reader Hide/Report/Block; share/copy unchanged; permalink mirrored |
| Hidden posts screen | **DONE** | Profile -> Hidden posts, newest first, per-row Unhide; loading/empty/error states |
| Tests | **PASS** | `test/board/post_menu_controls_test.dart` (10); full suite 899 pass, analyze clean, format 0 |
| Device pass | **OPEN** | signed-in menu/hide/block/hidden posts not exercised on the emulator |
| Release | **NOT STARTED** | `v1.0.0+29` preserved; owner approval required |

## Previous - P43 official timetable + community completion (started 2026-11-25)

Revised handoff: coherent UI, source-backed official timetable as the default
discovery mode, completed Journey Board (post edit/delete + media cleanup,
comment replies/edit/delete/report, blocks, receipts), a real staff moderation
console, Norfold as reference only, and **no hosted database change** until the
owner approves the gate. Baseline app `f058afc`, docs `3b3812b`, release
`v1.0.0+29` preserved.

| Task | State | Evidence / next gate |
|---|---|---|
| Official timetable dataset | DONE | Both PDFs SHA-256 hashed; 130 intercity rows transcribed with page+serial; 4 ambiguous printed rows excluded; mail/express + commuter tables recorded as not imported; builder validates times/stations/serials |
| Official timetable app mode | DONE | `lib/features/timetable` models/repository/query/list/detail/station screens + home entry; analyze clean; 21 new tests in `test/timetable` |
| Official timetable public page | LIVE | `timetable.html` on Pages, 126 published rows rendered from `site/data/official-timetable.json`; 10 Node tests; deploy run 45562642693 success at `0e8c495` |
| Post edit/delete + My Posts | DONE | `f667516`: pre-filled editor, edited marker, ordered attachments, queue-first delete with retry, My posts + pending banner; `post_edit_test`/`post_delete_cleanup_test`/`my_posts_test` |
| Comment replies/edit/delete/report | DONE | `f667516`: one-level replies, inline own-row edit, delete states reply count, report into the unified queue; `comment_thread_p43_test` (1097 lines) + realtime tests |
| Moderation console + roles + blocks + receipts | DONE | `f667516`: capability gate, queue/case/decide, append-only audit, one-way blocks, receipts; 12 test files under `test/moderation` |
| P43 migrations (6 files) | **APPLIED 2026-12-01** | 1-4 additive (threading, post editing + cleanup queue, moderation console, private `post-media` + signed URLs); 5-6 are fix-ups written during the apply: symmetric `is_blocked` and anon `EXECUTE` revoked on 12 RPCs. Rehearsed inside `begin … rollback` first; `docs/P43_DATABASE_GATE.md` §9 |
| Hosted database | **APPLIED, LIVE** | `psuzlyingfmstnyfvlnj` history `20261126000001`-`20261126000006`, verified per file |
| New Android release | NOT STARTED | Owner approval required; `+29` preserved |
| Device run | LAUNCH ONLY | debug APK installs and starts on API 36; onboarding + sign-in gate render. Signed-in board/console needs a hosted test account (auth write) - gated |
| UI polish + before/after screenshots | **STARTED** | measured list in `docs/P43_POLISH.md`: media height cap (site 434 px / app 420 dp) and timetable density 27 061 -> 14 543 px shipped and re-measured live (`164928e`, `c13f22e`); Sass/CSS drift guard added. Remaining: app timetable card + per-tab captures, blocked on a signed-in session |
| Full CI | GREEN | local suite 867 pass + analyze clean + format 0; GH "Flutter CI - main only" success on `2fac961`, `aa7ca6c`, `5312787`, `66f1644` |
| Release candidate | PENDING | needs the DB gate first; `v1.0.0+29` preserved |
| Owner database gate | **DONE 2026-12-01** | Applied through the hosted Supabase MCP server (OAuth, project-scoped) after a full rolled-back rehearsal; two defects found and fixed forward (block symmetry, anon grants). First `ADMIN` seeded for `sanjidamahi2005@gmail.com`. Open: signed-in device pass, release decision |

## P42 social web publication (2026-11-24/25)

Owner asked for a genuinely functional academic social transport prototype: a
live site backed by Supabase, real cross-account posts with permanent links,
multi-format attachments in Storage, public author identity, preserved
comments/likes/dislikes/ratings and reporting, proven with two independent
accounts. Published on `main` in seven direct commits (`c8565cd` … `c556e5d`).

| Task | State | Evidence / next gate |
|---|---|---|
| P42 hosted schema (`20261124000001_p42_social_web.sql`) | APPLIED | Management API HTTP 201 on `psuzlyingfmstnyfvlnj`; recorded in `supabase_migrations.schema_migrations`; attachments/views/reports/rate limits/bucket allowlist/realtime membership |
| P42 app feature (attachments, permalinks, profile, reporting, share) | PUBLISHED | 675 Flutter tests, analyze clean, format 229/0; CI success 45451672940 / 45451935841 |
| P42 public website | LIVE | https://sa-mahi12.github.io/RailMate-BD/ by deploy-pages; feed, post and profile pages verified in real Chrome with real data |
| P42 cross-account evidence | HOSTED PASS | run `mwv0r1ce33dd`, 22 checks: A publishes image+video+PDF+2 links, B reads/comments/likes/rates, cross-delete denied, report hidden from A, foreign storage path and self-report rejected, repeat report updates in place |
| P42 independent review | NO CRITICAL; IMPORTANT FIXED | storage_path was shape-only checked (fixed by `post_attachments_path_owner_chk`); cap-on-update, server-clock created_at, report upsert and self-report guard also fixed; three Dart-level follow-ups accepted for the next release |
| P42 uploaded-video playback | BROWSER PASS | deployed page, 848x480, `paused=false`, same element still playing after 37.7 s across a 20 s refresh boundary |
| Signed +29 with the P42 app changes | PUBLISHED + VERIFIED | release run 45453959869 from 84dd332; universal APK SHA256 matches the GitHub digest and SHA256SUMS, versionCode 29, apksigner exit 0 on the +28 certificate, P42 symbols inside libapp.so, `+28` untouched |
| Android device run of composer/attachments/deep links | BLOCKED_NO_DEVICE | Unit-tested only; no phone or emulator tap-through in this packet |
| Per-post Open Graph previews | NOT CLAIMED | Static hosting has no per-post HTML; documented in `docs/P42_SOCIAL_WEB.md` |

## Previous - P41 publication (2026-11-23)

Owner authorized controlled publication and one new signed +28 on 2026-11-21;
execution was 2026-11-23. The 18 reviewed app paths are committed and pushed as
`a3d2c30`, source CI succeeded, and committed-HEAD local checks passed. Release
and artifact gates are recorded when observed, not predicted.

| Task | State | Evidence / next gate |
|---|---|---|
| P41 original implementation + signed release | HISTORICAL CI; NOT CLOSURE | 8df1654/+27, pre-fix630/21/11; known packaging and Telegram defects |
| P41 corrective source publication | PUBLISHED | a3d2c30, exact18 paths, CI 45212454835 success; local committed-HEAD 639/33/11, format214/0, analyze clean, deno fmt4/0 |
| P41 documentation reconciliation | PUBLISHING | README/matrix/acceptance/current/closure/ledger/guides reconciled; secret scan0, diff-check0; docs published after this record |
| Telegram hosted setup + real contact + teacher acceptance | BLOCKED_OWNER | Migration staged, functions not deployed, bot not configured; no live provider proof |
| Google requirement | BLOCKED_OWNER / DEVIATION | OSM delivered; secure JS origin, key/billing/live test or teacher acceptance needed |
| Live OpenRouter rewrite | BLOCKED_OWNER | Owner BYOK key/consent; no provider success claimed |
| Corrected signed +28 release | PUBLISHED | Run 45213896700 success; 8 assets, digests, v2 signatures, versionCode4028, map-provider.js present in all APKs/AAB; +27 preserved |
| Physical-phone smoke test | BLOCKED_OWNER | No connected physical phone; 26-row checklist unperformed; +28 emulator launch only |
| Historical exposed-credential retirement | BLOCKED_OWNER / URGENT | Legacy JWT anon+service_role still live and consumed by Pages `config.js` and the `+30` APK via `vars.SUPABASE_ANON_KEY`. Dashboard button exists but disabling now breaks site + app; needs coordinated publishable-key release, then disable |

## Historical preparation board (superseded, retained)

| Task | State | Owner session | Files | Gate |
|---|---|---|---|---|
| SET-01 Preflight | TODO | main | setup logs | exact identity + memory |
| SET-02 Two repos | TODO | main | GitHub | two main branches only |
| SET-03 Hosted Supabase | TODO | main | project | URL, publishable key, costs, RLS plan |
| SET-04 AgentRouter/DeepSeek | TODO | main | private config | verified route + one cheap test |
| SET-05 Free worker models | TODO | main | roster | exact model IDs + session IDs |
| SET-06 Skills/MCP/LSP | TODO | main | .opencode | only selected servers start |
| SET-07 Flutter baseline | TODO | worker A/main | code repo | phone launch + CI |
| APP-01 Authentication | TODO | worker A | feature/auth | verified flow |
| APP-02 Trip search | TODO | worker B | feature/search | hosted data |
| APP-03 Multi-seat atomic booking | TODO | worker A | booking/backend | contention proof |
| APP-04 Demo payment and tickets | TODO | worker B | ticket | no real payment |
| APP-05 Journey Board | TODO | worker A | board | live data |
| APP-06 Station Guide | TODO | worker B | guide | media/map/animation |
| APP-07 ML and BYOK | TODO | worker A/B disjoint | ml/ai | actual model and provider |
| APP-08 CI/device/release | TODO | main | workflow/evidence | build+device truth |
