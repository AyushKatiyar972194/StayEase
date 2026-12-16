"""
Academic Diagram Generator for StayEase MCA Project Synopsis.
Generates clean, high-resolution (300 DPI), zero-overlap academic
engineering diagrams grounded strictly in the StayEase source code.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Polygon, FancyArrowPatch, Rectangle, Ellipse

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

NAVY = "#1B365D"
DARK = "#111827"
SLATE = "#374151"
BORDER = "#1F2937"
FILL_LIGHT = "#F8FAFC"
FILL_HEADER = "#E5E7EB"
FILL_TIER = "#F4F6F8"
FILL_ACCENT = "#EDF2F7"
FILL_STORE = "#FAFAFA"
WHITE = "#FFFFFF"


def init_canvas(w_in, h_in):
    """Equal unit scale: 1 unit = 0.1 inch -> zero circle/square distortion."""
    fig, ax = plt.subplots(figsize=(w_in, h_in), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.set_xlim(0, w_in * 10)
    ax.set_ylim(0, h_in * 10)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def draw_box(ax, x, y, w, h, title=None, lines=None, fc=WHITE, ec=BORDER, lw=1.2,
             rounding=0.7, title_fs=9.2, body_fs=7.7, header_fc=None, bold_title=True, align="center"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={rounding}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(patch)

    if header_fc and title:
        hdr_h = min(h * 0.25, 4.4)
        hdr = FancyBboxPatch(
            (x, y + h - hdr_h), w, hdr_h,
            boxstyle=f"round,pad=0,rounding_size={rounding * 0.6}",
            facecolor=header_fc, edgecolor=ec, linewidth=lw * 0.85, zorder=3.5
        )
        ax.add_patch(hdr)
        ax.text(
            x + w / 2, y + h - hdr_h / 2, title,
            ha="center", va="center", fontsize=title_fs,
            fontweight="bold" if bold_title else "normal", color=DARK, zorder=4
        )
        if lines:
            tx = x + w / 2 if align == "center" else x + 1.3
            ax.text(
                tx, y + (h - hdr_h) / 2, "\n".join(lines),
                ha=align, va="center", fontsize=body_fs,
                color=SLATE, linespacing=1.35, zorder=4
            )
    else:
        if title and lines:
            ax.text(
                x + w / 2, y + h * 0.72, title,
                ha="center", va="center", fontsize=title_fs,
                fontweight="bold" if bold_title else "normal", color=DARK, zorder=4
            )
            tx = x + w / 2 if align == "center" else x + 1.3
            ax.text(
                tx, y + h * 0.34, "\n".join(lines),
                ha=align, va="center", fontsize=body_fs,
                color=SLATE, linespacing=1.3, zorder=4
            )
        elif title:
            ax.text(
                x + w / 2, y + h / 2, title,
                ha="center", va="center", fontsize=title_fs,
                fontweight="bold" if bold_title else "normal",
                color=DARK, linespacing=1.28, zorder=4
            )


def draw_arrow(ax, x1, y1, x2, y2, label=None, label_pos=0.5, dx=0, dy=0,
               style="-|>", ls="-", lw=1.1, fs=7.3, rad=0.0, color=BORDER):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=style,
        mutation_scale=11,
        linewidth=lw,
        linestyle=ls,
        color=color,
        connectionstyle=f"arc3,rad={rad}",
        zorder=5
    )
    ax.add_patch(arr)
    if label:
        lx = x1 + (x2 - x1) * label_pos + dx
        ly = y1 + (y2 - y1) * label_pos + dy
        ax.text(
            lx, ly, label,
            ha="center", va="center", fontsize=fs, color=DARK,
            bbox=dict(boxstyle="round,pad=0.2", facecolor=WHITE, edgecolor="none", alpha=0.95),
            zorder=6
        )


def draw_actor(ax, cx, cy, label, fs=8.3):
    head = Circle((cx, cy + 4.2), 1.6, facecolor=WHITE, edgecolor=DARK, linewidth=1.3, zorder=4)
    ax.add_patch(head)
    ax.plot([cx, cx], [cy + 2.6, cy - 1.0], color=DARK, lw=1.3, zorder=4)
    ax.plot([cx - 2.3, cx + 2.3], [cy + 1.5, cy + 1.5], color=DARK, lw=1.3, zorder=4)
    ax.plot([cx, cx - 1.8], [cy - 1.0, cy - 4.0], color=DARK, lw=1.3, zorder=4)
    ax.plot([cx, cx + 1.8], [cy - 1.0, cy - 4.0], color=DARK, lw=1.3, zorder=4)
    ax.text(cx, cy - 5.2, label, ha="center", va="top", fontsize=fs, fontweight="bold", color=DARK, zorder=4)


def draw_diamond(ax, cx, cy, w, h, label, fs=7.8):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    poly = Polygon(pts, closed=True, facecolor=FILL_LIGHT, edgecolor=DARK, linewidth=1.2, zorder=3.5)
    ax.add_patch(poly)
    ax.text(cx, cy, label, ha="center", va="center", fontsize=fs, fontweight="bold", color=DARK, zorder=4)


def draw_dfd_store(ax, x, y, w, h, code, name, fs=8.0):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=FILL_STORE, edgecolor="none", zorder=2))
    ax.plot([x, x + w], [y + h, y + h], color=DARK, lw=1.3, zorder=4)
    ax.plot([x, x + w], [y, y], color=DARK, lw=1.3, zorder=4)
    ax.plot([x, x], [y, y + h], color=DARK, lw=1.3, zorder=4)
    ax.plot([x + 6.5, x + 6.5], [y, y + h], color=DARK, lw=1.0, zorder=4)
    ax.text(x + 3.25, y + h / 2, code, ha="center", va="center", fontsize=fs, fontweight="bold", color=DARK, zorder=4)
    ax.text(x + 6.5 + (w - 6.5) / 2, y + h / 2, name, ha="center", va="center", fontsize=fs, color=DARK, zorder=4)


def draw_dfd_process(ax, cx, cy, r, num, label, fs=7.8):
    c = Circle((cx, cy), r, facecolor=FILL_LIGHT, edgecolor=DARK, linewidth=1.4, zorder=3.5)
    ax.add_patch(c)
    ax.plot([cx - r * 0.88, cx + r * 0.88], [cy + r * 0.36, cy + r * 0.36], color=DARK, lw=0.9, zorder=4)
    ax.text(cx, cy + r * 0.62, num, ha="center", va="center", fontsize=fs - 0.3, fontweight="bold", color=NAVY, zorder=4)
    ax.text(cx, cy - r * 0.2, label, ha="center", va="center", fontsize=fs, fontweight="bold", color=DARK, linespacing=1.2, zorder=4)


# ==============================================================================
# 1. OVERALL SYSTEM ARCHITECTURE DIAGRAM
# ==============================================================================
def build_system_architecture():
    fig, ax = init_canvas(12.6, 8.8)  # 126 x 88

    # Tier 1: Presentation
    ax.add_patch(FancyBboxPatch((3, 66), 120, 19, boxstyle="round,pad=0,rounding_size=1.2",
                                facecolor=FILL_TIER, edgecolor="#9CA3AF", lw=1.0, ls="--", zorder=1))
    ax.text(5, 82.8, "CLIENT / PRESENTATION TIER (Browser)", fontsize=9.0, fontweight="bold", color=NAVY, zorder=2)

    draw_box(ax, 6, 68.5, 35, 11.5, "EJS Server-Rendered UI",
             ["ejs-mate Layouts + Bootstrap 5", "Explore, Filter, Compare & Details"], fc=WHITE)
    draw_box(ax, 45.5, 68.5, 35, 11.5, "Client-Side Interactivity",
             ["Fetch API (/api/ai/* & Bookings)", "Tax Toggle & Price Calculator"], fc=WHITE)
    draw_box(ax, 85, 68.5, 35, 11.5, "Client SDK Widgets",
             ["Mapbox GL JS Interactive Map", "Razorpay Checkout & Google Sign-In"], fc=WHITE)

    # Tier 2: Application Server (tier title sits between left arrow and middle arrow!)
    ax.add_patch(FancyBboxPatch((3, 28), 120, 33, boxstyle="round,pad=0,rounding_size=1.2",
                                facecolor=FILL_TIER, edgecolor="#9CA3AF", lw=1.0, ls="--", zorder=1))
    ax.text(17.5, 58.6, "APPLICATION SERVER TIER (Node.js + Express.js — app.js)", fontsize=9.0, fontweight="bold", color=NAVY, zorder=2)

    draw_box(ax, 6, 47.5, 114, 8.2, "Security, Session & Validation Middleware",
             ["express-session + connect-mongo  |  Passport.js (Local & Google OAuth 2.0)  |  isLoggedIn, isOwner, isReviewAuthor",
              "Joi Payload Validation  |  In-Memory Sliding Rate Limiter  |  Multer Multipart Image Filter (4 MB Max)"],
             fc=FILL_ACCENT, ec=NAVY, body_fs=7.5)

    draw_box(ax, 6, 30.5, 20.5, 13.5, "Listings Module", ["routes/listing.js", "controllers/listings.js", "CRUD, Multi-Filter,", "AI Search & Geocode"], fc=WHITE, body_fs=7.3, title_fs=8.6)
    draw_box(ax, 29, 30.5, 20.5, 13.5, "Users & Auth", ["routes/user.js", "controllers/users.js", "Signup, Verify,", "OAuth & Reset Flow"], fc=WHITE, body_fs=7.3, title_fs=8.6)
    draw_box(ax, 52, 30.5, 22, 13.5, "Reservations", ["routes/reservation.js", "controllers/reservations", "Server Tax Pricing,", "HMAC Verify & Cancel"], fc=WHITE, body_fs=7.3, title_fs=8.6)
    draw_box(ax, 76.5, 30.5, 20.5, 13.5, "Reviews", ["routes/review.js", "controllers/reviews.js", "Rating Validation", "& Cascade Cleanup"], fc=WHITE, body_fs=7.3, title_fs=8.6)
    draw_box(ax, 99.5, 30.5, 20.5, 13.5, "AI Service Layer", ["routes/ai.js", "services/aiService.js", "NL Parse, Q&A, Tips,", "Compare & Sentiment"], fc=WHITE, body_fs=7.3, title_fs=8.6)

    # Tier 3: Data & External Services (Tier label sits cleanly at BOTTOM-LEFT)
    ax.add_patch(FancyBboxPatch((3, 2.5), 120, 19.5, boxstyle="round,pad=0,rounding_size=1.2",
                                facecolor=FILL_TIER, edgecolor="#9CA3AF", lw=1.0, ls="--", zorder=1))
    ax.text(5, 3.8, "DATA PERSISTENCE & EXTERNAL SERVICES TIER", fontsize=8.8, fontweight="bold", color=NAVY, zorder=2)

    draw_box(ax, 6, 6.8, 34, 13.5, "MongoDB Atlas (Mongoose ODM)",
             ["Collections: Users, Listings, Reviews,", "Reservations, Sessions (connect-mongo)", "Compound Indexes & Post-Delete Hooks"], fc=WHITE, header_fc=FILL_HEADER, body_fs=7.4)
    draw_box(ax, 42.5, 6.8, 25, 13.5, "Cloudinary & Mapbox",
             ["Cloudinary Image Storage", "Mapbox Forward Geocoding", "(GeoJSON Point Output)"], fc=WHITE, header_fc=FILL_HEADER, body_fs=7.4)
    draw_box(ax, 70, 6.8, 24.5, 13.5, "Razorpay & Nodemailer",
             ["Razorpay Orders / Refunds", "HMAC-SHA256 Key Check", "Gmail SMTP Mailer"], fc=WHITE, header_fc=FILL_HEADER, body_fs=7.4)
    draw_box(ax, 97, 6.8, 23, 13.5, "LLM Provider (REST)",
             ["Groq Cloud API", "Llama 3.3 70B Versatile", "(via Axios HTTP Client)"], fc=WHITE, header_fc=FILL_HEADER, body_fs=7.4)

    # Tier 1 <-> Tier 2 arrows completely clear of Tier 2 heading text
    draw_arrow(ax, 12.0, 68.5, 12.0, 55.7, "HTTP / SSR Views", label_pos=0.35, style="<|-|>")
    draw_arrow(ax, 73.5, 68.5, 73.5, 55.7, "JSON REST / Ajax", label_pos=0.35, style="<|-|>")
    draw_arrow(ax, 102.5, 68.5, 102.5, 55.7, "OAuth / SDK Callback", label_pos=0.35, style="<|-|>")

    # Middleware -> Modules
    for cx in [16.25, 39.25, 63, 86.75, 109.75]:
        draw_arrow(ax, cx, 47.5, cx, 44.0, lw=1.0)

    # Modules -> Tier 3 clean paths
    draw_arrow(ax, 16.25, 30.5, 16.25, 20.3, "Mongoose ODM", dx=-4.0, style="<|-|>", fs=7.1)
    draw_arrow(ax, 36.0, 30.5, 25.0, 20.3, style="<|-|>", lw=0.9)
    draw_arrow(ax, 60.0, 30.5, 31.0, 20.3, style="<|-|>", lw=0.9)
    draw_arrow(ax, 84.0, 30.5, 37.0, 20.3, style="<|-|>", lw=0.9)

    draw_arrow(ax, 22.0, 30.5, 55.0, 20.3, "Upload / Geocode", label_pos=0.52, dx=4.0, style="<|-|>", fs=7.1)
    draw_arrow(ax, 65.0, 30.5, 79.0, 20.3, "Order / Refund", label_pos=0.45, dx=2.0, style="<|-|>", fs=7.1)
    draw_arrow(ax, 41.0, 30.5, 74.0, 20.3, "SMTP Mail", label_pos=0.58, dx=-2.5, ls="--", fs=6.9)
    draw_arrow(ax, 109.75, 30.5, 109.75, 20.3, "HTTPS Prompts", dx=4.2, style="<|-|>", fs=7.1)

    path = os.path.join(OUT_DIR, "fig_1_system_architecture.png")
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 2. USE CASE DIAGRAM
# ==============================================================================
def build_use_case():
    fig, ax = init_canvas(12.0, 9.6)  # 120 x 96

    ax.add_patch(FancyBboxPatch((25, 4), 70, 88, boxstyle="round,pad=0,rounding_size=1.2",
                                facecolor=WHITE, edgecolor=DARK, lw=1.6, zorder=1))
    ax.text(60, 89.2, "StayEase Property Rental & Booking Platform", ha="center", va="center",
            fontsize=10.5, fontweight="bold", color=NAVY, zorder=3)

    draw_actor(ax, 11, 72, "Guest / Visitor")
    draw_actor(ax, 11, 45, "Authenticated User\n(Tenant)")
    draw_actor(ax, 11, 18, "Property Owner\n(Host)")

    draw_arrow(ax, 11, 55, 11, 61.5, lw=1.2)
    draw_arrow(ax, 11, 28, 11, 34.5, lw=1.2)

    draw_actor(ax, 109, 72, "Google OAuth &\nNodemailer SMTP", fs=8.0)
    draw_actor(ax, 109, 45, "Razorpay Gateway", fs=8.0)
    draw_actor(ax, 109, 18, "Cloudinary, Mapbox\n& LLM APIs", fs=8.0)

    def draw_uc(cx, cy, label, w=29, h=4.8):
        ell = Ellipse((cx, cy), w, h, facecolor=FILL_LIGHT, edgecolor=DARK, lw=1.1, zorder=3)
        ax.add_patch(ell)
        ax.text(cx, cy, label, ha="center", va="center", fontsize=7.9, color=DARK, zorder=4)

    left_ucs = [
        (44, 82, "Browse, Filter & Sort Properties"),
        (44, 75, "Natural Language AI Search"),
        (44, 68, "View Gallery, Map & Property AI"),
        (44, 61, "Side-by-Side Compare Properties"),
        (44, 51, "Reserve Stay & Date Overlap Check"),
        (44, 44, "Write / Delete Property Reviews"),
        (44, 37, "View & Cancel My Bookings"),
        (44, 26, "Create Property Listing"),
        (44, 19, "Edit / Delete Own Property"),
        (44, 12, "Check Completeness Score"),
    ]
    right_ucs = [
        (76, 79, "Sign Up / Login / Reset Password"),
        (76, 71, "Sign In via Google OAuth 2.0"),
        (76, 48, "Complete Razorpay Payment"),
        (76, 40, "AI Review Enhance & Sentiment"),
        (76, 22, "Upload Categorized Photos"),
        (76, 13, "AI Listing Assistant Generation"),
    ]

    for cx, cy, lbl in left_ucs + right_ucs:
        draw_uc(cx, cy, lbl, w=28.5, h=4.6)

    for ty in [82, 75, 68, 61]:
        ax.plot([14.5, 29.8], [73, ty], color=SLATE, lw=0.95, zorder=2)
    draw_arrow(ax, 14.5, 76, 61.8, 79, style="-", lw=0.8, ls="--", rad=-0.16)
    draw_arrow(ax, 14.5, 75, 61.8, 71, style="-", lw=0.8, ls="--", rad=0.05)

    for ty in [51, 44, 37]:
        ax.plot([14.5, 29.8], [46, ty], color=SLATE, lw=0.95, zorder=2)
    draw_arrow(ax, 14.5, 46, 61.8, 48, style="-", lw=0.8, ls="--", rad=-0.05)
    draw_arrow(ax, 14.5, 45, 61.8, 40, style="-", lw=0.8, ls="--", rad=0.05)

    for ty in [26, 19, 12]:
        ax.plot([14.5, 29.8], [19, ty], color=SLATE, lw=0.95, zorder=2)
    draw_arrow(ax, 14.5, 19, 61.8, 22, style="-", lw=0.8, ls="--", rad=-0.05)
    draw_arrow(ax, 14.5, 18, 61.8, 13, style="-", lw=0.8, ls="--", rad=0.08)

    ax.plot([90.2, 105.5], [79, 73], color=SLATE, lw=0.95, zorder=2)
    ax.plot([90.2, 105.5], [71, 73], color=SLATE, lw=0.95, zorder=2)
    ax.plot([90.2, 105.5], [48, 46], color=SLATE, lw=0.95, zorder=2)
    ax.plot([58.2, 105.5], [37, 45], color=SLATE, lw=0.85, ls="--", zorder=2)
    ax.plot([90.2, 105.5], [40, 20], color=SLATE, lw=0.85, ls=":", zorder=2)
    ax.plot([90.2, 105.5], [22, 19], color=SLATE, lw=0.95, zorder=2)
    ax.plot([90.2, 105.5], [13, 18], color=SLATE, lw=0.95, zorder=2)

    path = os.path.join(OUT_DIR, "fig_2_use_case.png")
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 3. ACTIVITY DIAGRAM FOR PROPERTY BOOKING
# ==============================================================================
def build_activity_booking():
    fig, ax = init_canvas(11.6, 10.6)  # 116 x 106

    ax.add_patch(Circle((50, 101.5), 1.6, facecolor=DARK, edgecolor=DARK, zorder=4))
    draw_box(ax, 30, 91.5, 40, 5.2, "Select Property & Booking Dates", fc=FILL_LIGHT, rounding=1.5, title_fs=8.5)
    draw_arrow(ax, 50, 99.9, 50, 96.7)

    draw_diamond(ax, 50, 84, 24, 7.6, "User Logged In?", fs=8.0)
    draw_arrow(ax, 50, 91.5, 50, 87.8)

    draw_box(ax, 79, 80.5, 29, 7.0, "Redirect to /login &\nAuthenticate Session", fc=WHITE, rounding=1.0, title_fs=8.0)
    draw_arrow(ax, 62, 84, 79, 84, "No", label_pos=0.5, dy=2.0)
    draw_arrow(ax, 93.5, 87.5, 70, 94.1, "Return", label_pos=0.45, dx=3.5, dy=2.2, rad=-0.2)

    draw_box(ax, 25, 70.5, 50, 6.2, "Submit POST /reservations\n(listingId, checkIn, checkOut, numberOfGuests)", fc=WHITE, rounding=1.2, title_fs=8.0)
    draw_arrow(ax, 50, 80.2, 50, 76.7, "Yes", label_pos=0.45, dx=3.5)

    draw_box(ax, 18, 59.5, 64, 7.0, "Server Validation & Authoritative Pricing\nvalidateDates() + computeServerPrice(Subtotal + 18% GST)\nCheck Confirmed / Active Pending Overlap", fc=FILL_ACCENT, rounding=1.2, title_fs=7.6)
    draw_arrow(ax, 50, 70.5, 50, 66.5)

    draw_diamond(ax, 50, 50.5, 24, 7.6, "Dates Available?", fs=8.0)
    draw_arrow(ax, 50, 59.5, 50, 54.3)

    draw_box(ax, 3, 47, 25, 7.0, "Return HTTP 400 Error\nPrompt Alternate Dates", fc=WHITE, rounding=1.0, title_fs=7.8)
    draw_arrow(ax, 38, 50.5, 28, 50.5, "Conflict", label_pos=0.5, dy=2.2)

    draw_box(ax, 19, 38, 62, 5.8, "Save 'pending' Reservation & Create Razorpay Order ID", fc=WHITE, rounding=1.2, title_fs=8.0)
    draw_arrow(ax, 50, 46.7, 50, 43.8, "Available", label_pos=0.45, dx=5.2)

    draw_box(ax, 20, 28.5, 60, 5.8, "Open Razorpay Checkout Modal & Complete Payment", fc=FILL_LIGHT, rounding=1.2, title_fs=8.0)
    draw_arrow(ax, 50, 38, 50, 34.3)

    draw_diamond(ax, 50, 20.5, 26, 7.6, "Payment & HMAC\nSignature Valid?", fs=7.6)
    draw_arrow(ax, 50, 28.5, 50, 24.3)

    draw_box(ax, 3, 17, 25, 7.0, "Mark Reservation 'failed'\nRender /reservations/failed", fc=WHITE, rounding=1.0, title_fs=7.6)
    draw_arrow(ax, 37, 20.5, 28, 20.5, "Invalid / Failed", label_pos=0.5, dy=2.2, fs=7.0)

    draw_diamond(ax, 88, 20.5, 24, 7.6, "No Race Condition\nOverlap?", fs=7.4)
    draw_arrow(ax, 63, 20.5, 76, 20.5, "Valid", label_pos=0.5, dy=2.0)

    draw_box(ax, 76, 4, 28, 7.2, "Mark 'failed' (HTTP 409)\n& Trigger Automatic Refund", fc=WHITE, rounding=1.0, title_fs=7.6)
    draw_arrow(ax, 88, 16.7, 88, 11.2, "Conflict", label_pos=0.5, dx=4.8)

    draw_box(ax, 32, 4, 36, 7.2, "Update Reservation 'confirmed'\nRedirect to /reservations/success", fc=FILL_ACCENT, ec=NAVY, rounding=1.2, title_fs=8.0)
    draw_arrow(ax, 76, 20.5, 65, 11.2, "Clear", label_pos=0.45, dx=-4.2, dy=1.8, rad=-0.15)

    ax.add_patch(Circle((15.5, 7.6), 2.0, facecolor=WHITE, edgecolor=DARK, lw=1.4, zorder=4))
    ax.add_patch(Circle((15.5, 7.6), 1.1, facecolor=DARK, edgecolor=DARK, zorder=5))
    draw_arrow(ax, 32, 7.6, 17.5, 7.6)
    draw_arrow(ax, 15.5, 17.0, 15.5, 9.6, ls="--")

    path = os.path.join(OUT_DIR, "fig_3_activity_booking.png")
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 4. ENTITY RELATIONSHIP DIAGRAM (ERD)
# ==============================================================================
def build_er_diagram():
    fig, ax = init_canvas(12.8, 9.4)  # 128 x 94

    draw_box(ax, 4, 52, 48, 39, "Entity: User", [
        "PK  _id : ObjectId",
        "UK  email : String (lowercase, trimmed)",
        "    username : String",
        "    name : { givenName, familyName }",
        "UK  googleId : String (sparse)",
        "    hash / salt : String (passport-local-mongoose)",
        "    isVerified : Boolean",
        "    verificationToken / Expires | resetPasswordToken",
        "    preferences : { maxBudget, preferredLocation, category }",
        "FK  viewedProperties[] -> Listing._id"
    ], fc=WHITE, header_fc=FILL_HEADER, title_fs=9.4, body_fs=7.5, align="left")

    draw_box(ax, 68, 50, 56, 41, "Entity: Listing", [
        "PK  _id : ObjectId",
        "FK  owner -> User._id",
        "    title : String (required) | description : String",
        "    price : Number | category : Number",
        "    location, country : String",
        "    bedrooms : Number | furnishing : String",
        "    amenities[], highlights[] : [String]",
        "    image : { url, filename }",
        "    images[] : [{ url, filename, category }]",
        "    geometry : { type: 'Point', coordinates: [lng, lat] }",
        "FK  reviews[] -> Review._id"
    ], fc=WHITE, header_fc=FILL_HEADER, title_fs=9.4, body_fs=7.4, align="left")

    draw_box(ax, 4, 4, 48, 32, "Entity: Review", [
        "PK  _id : ObjectId",
        "FK  author -> User._id",
        "    rating : Number (min: 1, max: 5)",
        "    comment : String",
        "    createdAt : Date (default: Date.now)"
    ], fc=WHITE, header_fc=FILL_HEADER, title_fs=9.4, body_fs=7.8, align="left")

    draw_box(ax, 68, 3, 56, 35, "Entity: Reservation", [
        "PK  _id : ObjectId",
        "FK  listing -> Listing._id (required)",
        "FK  user -> User._id (required)",
        "    checkIn, checkOut : Date (required)",
        "    numberOfGuests : Number (min: 1)",
        "    totalPrice : Number (subtotal + 18% GST)",
        "    status : enum(pending, confirmed, failed, cancelled)",
        "    orderId, paymentId, paymentVerifiedAt",
        "    refundAmount, cancellationFee, refundStatus",
        "    createdAt, updatedAt (Mongoose timestamps)"
    ], fc=WHITE, header_fc=FILL_HEADER, title_fs=9.4, body_fs=7.4, align="left")

    draw_arrow(ax, 52, 74, 68, 74, "owns (1 : N)", label_pos=0.5, dy=2.4, style="<|-|>", fs=8.0)
    draw_arrow(ax, 28, 52, 28, 36, "authors (1 : N)", label_pos=0.5, dx=-8.0, style="<|-|>", fs=8.0)
    draw_arrow(ax, 96, 50, 96, 38, "reserved in (1 : N)", label_pos=0.5, dx=10.5, style="<|-|>", fs=8.0)

    draw_arrow(ax, 68, 58, 52, 30, "has reviews (1 : N)", label_pos=0.22, dx=-7.2, dy=2.0, style="<|-|>", fs=7.8)
    draw_arrow(ax, 52, 56, 68, 30, "books (1 : N)", label_pos=0.78, dx=6.2, dy=-1.0, style="<|-|>", fs=7.8)

    path = os.path.join(OUT_DIR, "fig_4_er_diagram.png")
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 5. DATA FLOW DIAGRAM - LEVEL 0 (CONTEXT DIAGRAM)
# ==============================================================================
def build_dfd_level0():
    fig, ax = init_canvas(12.6, 8.2)  # 126 x 82

    draw_dfd_process(ax, 63, 41, 13.5, "Process 0", "StayEase\nProperty Rental &\nBooking System", fs=8.8)

    draw_box(ax, 3, 56, 25, 13, "Guest / Tenant", ["Browser Client", "(Auth, Search, Book)"], fc=FILL_LIGHT, title_fs=9.0, body_fs=7.6)
    draw_box(ax, 3, 13, 25, 13, "Property Owner / Host", ["Browser Client", "(Create, Edit, Manage)"], fc=FILL_LIGHT, title_fs=9.0, body_fs=7.6)

    draw_box(ax, 96, 58, 27, 13, "Google OAuth &\nNodemailer SMTP", ["Profile & Email Verify", "Password Reset Mail"], fc=FILL_LIGHT, title_fs=8.6, body_fs=7.4)
    draw_box(ax, 96, 34.5, 27, 13, "Razorpay Payment\nGateway", ["Orders, Signatures", "& Refunds"], fc=FILL_LIGHT, title_fs=8.6, body_fs=7.4)
    draw_box(ax, 96, 10, 27, 14, "Cloudinary, Mapbox\n& AI APIs", ["Media CDN, Geocoding", "& Groq Cloud LLM"], fc=FILL_LIGHT, title_fs=8.6, body_fs=7.4)

    draw_arrow(ax, 28, 65, 52, 50, "Credentials, Filters,\nBooking & Review Input", label_pos=0.45, dx=2.5, dy=5.0, fs=7.3, rad=-0.16)
    draw_arrow(ax, 50, 44, 26, 56, "Property Views, Map,\nAI Replies & Confirmations", label_pos=0.52, dx=-2.5, dy=-4.8, fs=7.3, rad=-0.16)

    draw_arrow(ax, 28, 24, 50, 37, "Listing Data, Photos\n& AI Draft Prompts", label_pos=0.45, dx=-2.5, dy=4.8, fs=7.3, rad=-0.16)
    draw_arrow(ax, 52, 31, 28, 17, "Quality Score, Edit Views\n& Listing Status", label_pos=0.52, dx=3.0, dy=-4.8, fs=7.3, rad=-0.16)

    draw_arrow(ax, 74, 50, 96, 66, "OAuth Req / Reset Token", label_pos=0.48, dx=-3.5, dy=3.8, fs=7.2, rad=-0.15)
    draw_arrow(ax, 96, 60, 76, 45, "Verified Profile / Mail Sent", label_pos=0.48, dx=3.5, dy=-3.5, fs=7.2, rad=-0.15)

    draw_arrow(ax, 76.5, 43.2, 96, 43.2, "Create Order / Refund", label_pos=0.5, dy=2.4, fs=7.2)
    draw_arrow(ax, 96, 38.8, 76.5, 38.8, "Order ID / HMAC Sig", label_pos=0.5, dy=-2.4, fs=7.2)

    draw_arrow(ax, 74, 32, 96, 20, "Photos, Geo Query, Prompts", label_pos=0.48, dx=3.0, dy=3.5, fs=7.2, rad=-0.15)
    draw_arrow(ax, 96, 13, 73, 29, "URLs, Coords & AI JSON", label_pos=0.5, dx=-3.0, dy=-3.8, fs=7.2, rad=-0.15)

    path = os.path.join(OUT_DIR, "fig_5_dfd_level0.png")
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 6. DATA FLOW DIAGRAM - LEVEL 1
# ==============================================================================
def build_dfd_level1():
    fig, ax = init_canvas(13.6, 10.2)  # 136 x 102

    # External Entities ordered by caller proximity (User top 4, Owner bottom!)
    draw_box(ax, 3, 62, 22, 14, "User / Tenant", ["Browser Session", "(Auth, Search, Review, Book)"], fc=FILL_LIGHT, title_fs=8.6, body_fs=7.1)
    draw_box(ax, 3, 25, 22, 12, "Property Owner", ["Host Session", "(CRUD & Photos)"], fc=FILL_LIGHT, title_fs=8.6, body_fs=7.1)
    draw_box(ax, 3, 4, 22, 13, "External Services", ["Razorpay, Google,", "Cloudinary, Mapbox, AI"], fc=FILL_LIGHT, title_fs=8.4, body_fs=7.0)

    # Numbered Processes (top 4 for User, bottom 3.0 for Owner -> ZERO crossing!)
    draw_dfd_process(ax, 58, 90, 8.0, "1.0", "Auth &\nSessions", fs=7.5)
    draw_dfd_process(ax, 58, 72, 8.0, "2.0", "Discovery &\nAI Search", fs=7.5)
    draw_dfd_process(ax, 58, 54, 8.0, "4.0", "Reviews &\nAI Insights", fs=7.5)
    draw_dfd_process(ax, 58, 36, 8.0, "5.0", "Booking &\nPayments", fs=7.5)
    draw_dfd_process(ax, 58, 14, 8.0, "3.0", "Property &\nMedia CRUD", fs=7.5)

    # Data Stores
    draw_dfd_store(ax, 98, 89, 34, 6.2, "D1", "Users Collection")
    draw_dfd_store(ax, 98, 78, 34, 6.2, "D2", "Sessions Store")
    draw_dfd_store(ax, 98, 58, 34, 6.2, "D3", "Listings Collection")
    draw_dfd_store(ax, 98, 41, 34, 6.2, "D4", "Reviews Collection")
    draw_dfd_store(ax, 98, 22, 34, 6.2, "D5", "Reservations Collection")

    # Left Entities -> Processes (clean fanned pathways!)
    draw_arrow(ax, 25, 73, 50.5, 89, "Signup, Login & Reset", label_pos=0.45, dx=-1.5, dy=3.2, fs=7.0)
    draw_arrow(ax, 25, 69, 50, 72, "Filters, AI Search & Compare", label_pos=0.48, dy=2.4, fs=7.0)
    draw_arrow(ax, 25, 65, 50, 55, "Rating & Review", label_pos=0.48, dy=2.4, fs=7.0)
    draw_arrow(ax, 25, 62, 50.5, 39, "Dates, Guests & Cancel", label_pos=0.52, dx=3.5, dy=3.2, fs=7.0, rad=-0.06)

    draw_arrow(ax, 25, 30, 50.5, 16, "Property Form,\nPhotos & AI Prompt", label_pos=0.68, dx=-4.0, dy=-2.8, fs=6.9)

    draw_arrow(ax, 25, 13.5, 50.5, 33, "Order, HMAC & Refund", label_pos=0.72, dx=-5.0, dy=2.8, fs=6.9, style="<|-|>")
    draw_arrow(ax, 25, 9.5, 50, 12.5, "Cloudinary URLs & Map Coords", label_pos=0.5, dy=-2.8, fs=6.9, style="<|-|>")

    # Processes <-> Data Stores
    draw_arrow(ax, 66, 91, 98, 92, "User Record / OAuth ID", label_pos=0.5, dy=2.2, fs=7.0, style="<|-|>")
    draw_arrow(ax, 65.5, 87, 98, 81, "Session Cookie", label_pos=0.5, dy=2.2, fs=7.0, style="<|-|>")
    draw_arrow(ax, 66, 71, 98, 63, "Filtered & AI Listings", label_pos=0.5, dy=2.5, fs=7.0, style="<|-|>")
    draw_arrow(ax, 66, 52, 98, 44.5, "Review Docs & Summaries", label_pos=0.72, dy=-2.6, fs=6.9, style="<|-|>")
    draw_arrow(ax, 65.5, 56, 98, 60, "Push / Pull reviewId", label_pos=0.45, dy=2.5, fs=6.9, ls="--")
    draw_arrow(ax, 66, 34, 98, 25.5, "Booking / Refund State", label_pos=0.45, dx=-1.0, dy=-2.8, fs=6.9, style="<|-|>")
    draw_arrow(ax, 65.2, 39, 98, 58, "Verify Listing Price", label_pos=0.68, dx=-4.0, dy=2.8, fs=6.8, ls="--", rad=-0.08)
    draw_arrow(ax, 65.5, 17, 98, 58.2, "Save / Update / Delete", label_pos=0.38, dx=3.5, dy=-2.5, fs=6.9, style="<|-|>", rad=0.14)

    path = os.path.join(OUT_DIR, "fig_6_dfd_level1.png")
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    build_system_architecture()
    build_use_case()
    build_activity_booking()
    build_er_diagram()
    build_dfd_level0()
    build_dfd_level1()
    print("Generated all 6 polished StayEase synopsis diagrams successfully in:", OUT_DIR)
