"""R01: vector ERD PDF generated from the applied schema (no external renderer).

Reads nothing live; the inventory below mirrors the hosted `public` schema after
the P44 migrations (2026-12-03): 26 tables, two pages so every entity and
relationship stays legible at 200%+ zoom.

Regenerate: python docs/erd/generate_erd_pdf.py  (needs fpdf2: pip install fpdf2)
Output: docs/erd/railmate.pdf (A4 landscape, vector text/lines).
"""
from fpdf import FPDF

BOOKING_TABLES = [
    ("profiles", ["id uuid PK (FK auth.users casc)", "display_name text",
                  "created_at timestamptz"]),
    ("usernames", ["username text PK", "user_id uuid FK>profiles UQ casc",
                   "created_at timestamptz"]),
    ("stations", ["id uuid PK", "code text UQ", "name text",
                  "latitude numeric?", "longitude numeric?"]),
    ("trips", ["id uuid PK", "train_name text",
               "origin_station_id FK>stations",
               "destination_station_id FK>stations", "departure_at timestamptz",
               "arrival_at timestamptz (CHECK > dep)", "fare_bdt int",
               "active bool"]),
    ("bookings", ["id uuid PK", "user_id FK>profiles", "trip_id FK>trips",
                  "request_id UQ per user", "request_fingerprint text",
                  "status CONFIRMED|CANCELLED", "total_fare_bdt int",
                  "created_at / cancelled_at?"]),
    ("trip_seats", ["id uuid PK", "trip_id FK>trips",
                    "seat_code UQ per trip", "booking_id FK>bookings?"]),
    ("booking_passengers", ["id uuid PK", "booking_id FK>bookings casc",
                            "passenger_order 1..4", "passenger_name 2..80"]),
    ("booking_seats", ["id uuid PK", "booking_id FK>bookings casc",
                       "trip_seat_id FK>trip_seats",
                       "passenger_id FK>passengers"]),
]

COMMUNITY_TABLES = [
    ("posts", ["id uuid PK", "user_id FK>profiles", "body 1..2000",
               "image_path? post-media", "visibility visible|hidden",
               "edited_at? moderated_at? moderated_by?"]),
    ("post_comments", ["id uuid PK", "post_id FK>posts casc",
                       "user_id FK>profiles", "parent_comment_id?",
                       "body 1..500", "visibility", "edited_at? moderated_at?"]),
    ("post_reactions", ["post_id FK>posts casc PK",
                        "user_id FK>profiles PK", "reaction LIKE|DISLIKE"]),
    ("post_ratings", ["post_id FK>posts casc PK", "user_id FK>profiles PK",
                      "stars 1..5"]),
    ("post_attachments", ["id uuid PK", "post_id FK>posts casc",
                          "owner_id FK>profiles", "kind image|video|pdf|...",
                          "storage_path? / external_url?", "mime_type? size?",
                          "display_order / position"]),
    ("post_hides", ["user_id FK>profiles PK", "post_id FK>posts casc PK",
                    "created_at (per-reader hide = undo by delete)"]),
    ("post_reports", ["id uuid PK", "post_id FK>posts casc",
                      "reporter_id FK>profiles", "reason text",
                      "details text?", "status text"]),
    ("user_blocks", ["blocker_id FK>profiles PK",
                     "blocked_id FK>profiles PK (symmetric predicate)",
                     "created_at"]),
    ("user_reports", ["id uuid PK", "reported_user_id FK>profiles",
                      "reporter_id FK>profiles", "reason", "details?",
                      "status"]),
    ("user_sanctions", ["id uuid PK", "user_id FK>profiles", "kind",
                        "reason_code", "note?", "expires_at?", "issued_by?"]),
    ("moderation_cases", ["id uuid PK", "target_type post|comment|user",
                          "target_id uuid", "status open|resolved",
                          "last_report_at"]),
    ("moderation_reports", ["id uuid PK", "case_id FK>moderation_cases?",
                            "reporter_id FK>profiles", "target_type/id",
                            "reason / details?", "state"]),
    ("moderation_actions", ["id uuid PK", "case_id FK>moderation_cases",
                            "actor_id FK>profiles", "action text",
                            "target_type/id", "reason_code", "note?",
                            "before_state / after_state jsonb"]),
    ("post_media_cleanup", ["id uuid PK", "owner_id FK>profiles",
                            "post_id uuid", "storage_path / bucket",
                            "status", "attempts", "last_error?"]),
    ("staff_roles", ["user_id FK>profiles PK", "role ADMIN|MODERATOR",
                     "granted_by? granted_at"]),
    ("staff_capabilities", ["user_id FK>staff_roles PK",
                            "capability text PK", "granted_by? granted_at"]),
    ("staff_role_audit", ["id uuid PK", "actor_id FK>profiles",
                          "target_user_id FK>profiles", "action text",
                          "role_before? / role_after?", "capability?",
                          "created_at (append-only)"]),
]

BOOKING_POS = {
    "profiles": (0, 0), "usernames": (0, 1), "stations": (1, 0),
    "trips": (1, 1), "bookings": (2, 0), "trip_seats": (2, 1),
    "booking_passengers": (3, 0), "booking_seats": (3, 1),
}

BOOKING_EDGES = [
    ("usernames", "profiles", "1:1"), ("bookings", "profiles", "N:1"),
    ("bookings", "trips", "N:1"), ("trips", "stations", "N:1 x2"),
    ("trip_seats", "trips", "N:1"), ("trip_seats", "bookings", "N:1?"),
    ("booking_passengers", "bookings", "N:1 casc"),
    ("booking_seats", "bookings", "N:1 casc"),
    ("booking_seats", "trip_seats", "N:1"),
    ("booking_seats", "booking_passengers", "N:1"),
]

COMMUNITY_POS = {
    "posts": (0, 0), "post_comments": (1, 0), "post_reactions": (2, 0),
    "post_ratings": (3, 0), "post_attachments": (4, 0), "post_hides": (5, 0),
    "post_reports": (0, 1), "user_blocks": (1, 1), "user_reports": (2, 1),
    "user_sanctions": (3, 1), "moderation_cases": (4, 1),
    "moderation_reports": (5, 1), "moderation_actions": (0, 2),
    "post_media_cleanup": (1, 2), "staff_roles": (2, 2),
    "staff_capabilities": (3, 2), "staff_role_audit": (4, 2),
}

COMMUNITY_EDGES = [
    ("post_comments", "posts", "N:1 casc"),
    ("post_reactions", "posts", "N:1 casc"),
    ("post_ratings", "posts", "N:1 casc"),
    ("post_attachments", "posts", "N:1 casc"),
    ("post_hides", "posts", "N:1 casc"),
    ("post_reports", "posts", "N:1 casc"),
    ("moderation_reports", "moderation_cases", "N:1?"),
    ("moderation_actions", "moderation_cases", "N:1"),
    ("staff_capabilities", "staff_roles", "N:1"),
    ("staff_role_audit", "staff_roles", "N:1 (target)"),
]

W, H = 297, 210  # A4 landscape mm


def draw_page(pdf, title, subtitle, tables, pos, edges):
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(W, 8, title, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 7)
    pdf.cell(W, 4, subtitle, align="C", new_x="LMARGIN", new_y="NEXT")

    cols = max(c for c, _ in pos.values()) + 1
    rows = max(r for _, r in pos.values()) + 1
    top = 15
    colw = (W - 8) / cols
    rowh = (H - top - 6) / rows

    def center(name):
        c, r = pos[name]
        return (4 + c * colw + colw / 2, top + r * rowh + rowh / 2)

    centers = {name: center(name) for name, _ in tables}
    pdf.set_draw_color(180, 196, 200)
    pdf.set_line_width(0.2)
    for child, parent, label in edges:
        x1, y1 = centers[child]
        x2, y2 = centers[parent]
        pdf.line(x1, y1, x2, y2)
        pdf.set_font("Helvetica", "", 4.6)
        pdf.set_text_color(70, 90, 95)
        pdf.set_xy((x1 + x2) / 2 - 7, (y1 + y2) / 2 - 2)
        pdf.cell(14, 3, label, align="C")

    for name, cols_ in tables:
        cx, cy = centers[name]
        bw, bh = colw - 3, rowh - 3
        x, y = cx - bw / 2, cy - bh / 2
        pdf.set_fill_color(244, 247, 249)
        pdf.set_draw_color(14, 90, 102)
        pdf.set_line_width(0.3)
        pdf.rect(x, y, bw, bh, style="DF")
        pdf.set_text_color(14, 90, 102)
        pdf.set_font("Helvetica", "B", 6.5)
        pdf.set_xy(x, y + 0.8)
        pdf.cell(bw, 4, name, align="C")
        pdf.set_text_color(20, 30, 34)
        pdf.set_font("Helvetica", "", 4.4)
        pdf.set_xy(x + 1, y + 5)
        for col in cols_:
            pdf.set_x(x + 1)
            pdf.cell(bw - 2, 2.15, "- " + col, new_x="LMARGIN", new_y="NEXT")


def main():
    pdf = FPDF(orientation="L", format="A4")
    pdf.set_auto_page_break(False)
    pdf.set_title("RailMate BD ERD (applied schema, 2026-12-03)")
    draw_page(
        pdf,
        "RailMate BD - ERD 1/2: accounts, timetable and booking",
        "public schema, hosted Supabase. PK=primary key, FK>table=foreign key, "
        "UQ=unique, casc=on delete cascade, ?=nullable. DEMONSTRATION ONLY.",
        BOOKING_TABLES, BOOKING_POS, BOOKING_EDGES,
    )
    draw_page(
        pdf,
        "RailMate BD - ERD 2/2: community, moderation and staff",
        "Same public schema. Off-page FKs: posts/user rows -> profiles; "
        "post_media_cleanup -> posts. Hide is per reader; staff mutations are "
        "RPC-only and audited. DEMONSTRATION ONLY.",
        COMMUNITY_TABLES, COMMUNITY_POS, COMMUNITY_EDGES,
    )
    pdf.output("docs/erd/railmate.pdf")
    print("wrote docs/erd/railmate.pdf")


if __name__ == "__main__":
    main()
