"""
Unified Dual-Output MCA Project Synopsis Builder for StayEase.
Generates two 100% content-identical documents from a single verified specification:
  1. StayEase_Project_Synopsis.docx (fully editable Microsoft Word document)
  2. StayEase_Project_Synopsis.pdf  (A4 publication PDF with live-measured TOC & page X of Y)
"""

import os
import json
from xml.sax.saxutils import escape as xml_escape
from PIL import Image as PILImage

# python-docx imports
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

# ReportLab imports
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Table, TableStyle,
    Image as RLImage, PageBreak, Spacer, NextPageTemplate, KeepTogether
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = r"C:\Users\Ayush\.gemini\antigravity\brain\6bf8fa25-bbbd-449b-b40a-c08ad411fb51\.user_uploaded\media_1797404176998_1ba1aa4a.jpg"
DOCX_OUT = os.path.join(BASE_DIR, "StayEase_Project_Synopsis.docx")
PDF_OUT = os.path.join(BASE_DIR, "StayEase_Project_Synopsis.pdf")

DOCX_NAVY = RGBColor(0x1B, 0x36, 0x5D)
DOCX_BLACK = RGBColor(0x11, 0x18, 0x27)
DOCX_MUTED = RGBColor(0x4B, 0x55, 0x63)

RL_NAVY = colors.HexColor("#1B365D")
RL_BLACK = colors.HexColor("#111827")
RL_MUTED = colors.HexColor("#4B5563")
RL_ALT_ROW = colors.HexColor("#F8FAFC")
RL_MAJOR_ROW = colors.HexColor("#F3F4F6")
RL_BORDER = colors.HexColor("#6B7280")
RL_LIGHT_BORDER = colors.HexColor("#D1D5DB")


# ==============================================================================
# SINGLE SOURCE OF TRUTH: COVER METADATA, INDEXES & 13 VERIFIED CHAPTERS
# ==============================================================================
STUDENT_ROWS = [
    ("Student Name", "Ayush Katiyar"),
    ("Course & Branch", "Master of Computer Applications (MCA)"),
    ("Semester / Section", "Semester III / Section A"),
    ("Admission Number", "2025M01410005"),
    ("University Roll Number", "2500320140036"),
    ("Subject Code", "25VC352"),
    ("Subject Name", "Full Stack"),
]

TOC_ENTRIES = [
    ("LIST OF FIGURES", "List of Figures", True),
    ("LIST OF TABLES", "List of Tables", True),
    ("CHAPTER 1:", "Chapter 1: Introduction", True),
    ("1.1 ", "1.1 Introduction to the Project", False),
    ("1.2 ", "1.2 Background", False),
    ("1.3 ", "1.3 Problem Identification", False),
    ("1.4 ", "1.4 Motivation", False),
    ("CHAPTER 2:", "Chapter 2: Project Objectives and Scope", True),
    ("2.1 ", "2.1 Project Objectives", False),
    ("2.2 ", "2.2 Scope of the Project", False),
    ("CHAPTER 3:", "Chapter 3: Existing and Proposed System", True),
    ("3.1 ", "3.1 Existing Approach", False),
    ("3.2 ", "3.2 Limitations of Existing Approach", False),
    ("3.3 ", "3.3 Proposed System", False),
    ("3.4 ", "3.4 Benefits of the Proposed System", False),
    ("CHAPTER 4:", "Chapter 4: Feasibility and Requirements", True),
    ("4.1 ", "4.1 Technical Feasibility", False),
    ("4.2 ", "4.2 Operational Feasibility", False),
    ("4.3 ", "4.3 Economic Feasibility", False),
    ("4.4 ", "4.4 Hardware Requirements", False),
    ("4.5 ", "4.5 Software Requirements", False),
    ("CHAPTER 5:", "Chapter 5: Technology Stack", True),
    ("5.1 ", "5.1 Frontend Technologies", False),
    ("5.2 ", "5.2 Backend Technologies", False),
    ("5.3 ", "5.3 Database and External Services", False),
    ("5.4 ", "5.4 Development and Deployment Tools", False),
    ("CHAPTER 6:", "Chapter 6: System Architecture and Workflow", True),
    ("6.1 ", "6.1 System Architecture", False),
    ("6.2 ", "6.2 Request and Response Flow", False),
    ("6.3 ", "6.3 User Workflow", False),
    ("6.4 ", "6.4 Property Owner Workflow", False),
    ("6.5 ", "6.5 Booking Workflow", False),
    ("6.6 ", "6.6 Deployment Architecture", False),
    ("CHAPTER 7:", "Chapter 7: Functional Modules \u2013 User Features", True),
    ("7.1 ", "7.1 User Registration and Email Verification", False),
    ("7.2 ", "7.2 Authentication, Google OAuth, and Password Recovery", False),
    ("7.3 ", "7.3 Property Discovery, Filtering, Sorting, and Search", False),
    ("7.4 ", "7.4 Property Details, Gallery, Map, and AI Tools", False),
    ("7.5 ", "7.5 Property Reviews and Sentiment Insights", False),
    ("7.6 ", "7.6 Booking Checkout, Payment Verification, and Cancellation", False),
    ("CHAPTER 8:", "Chapter 8: Functional Modules \u2013 Property Management", True),
    ("8.1 ", "8.1 Property Creation and AI Listing Assistance", False),
    ("8.2 ", "8.2 Categorized Multi-Image Upload and Cloudinary Storage", False),
    ("8.3 ", "8.3 Location Geocoding and Spatial Data Persistence", False),
    ("8.4 ", "8.4 Property Editing, Completeness Evaluation, and Deletion", False),
    ("8.5 ", "8.5 Absence of Dedicated Host Booking Dashboard and Admin Panel", False),
    ("CHAPTER 9:", "Chapter 9: Database Design and Data Management", True),
    ("9.1 ", "9.1 Database Overview", False),
    ("9.2 ", "9.2 Main Data Entities", False),
    ("9.3 ", "9.3 Database Relationships", False),
    ("9.4 ", "9.4 Data Validation and Integrity", False),
    ("9.5 ", "9.5 Database Configuration", False),
    ("CHAPTER 10:", "Chapter 10: Security, Validation and Error Handling", True),
    ("10.1 ", "10.1 Authentication and Authorization", False),
    ("10.2 ", "10.2 Password Protection", False),
    ("10.3 ", "10.3 Google OAuth Security", False),
    ("10.4 ", "10.4 API Validation and Payment Verification", False),
    ("10.5 ", "10.5 Environment Variables and Deployment Security", False),
    ("10.6 ", "10.6 Error Handling", False),
    ("CHAPTER 11:", "Chapter 11: Testing and Quality Assurance", True),
    ("11.1 ", "11.1 Purpose of Testing", False),
    ("11.2 ", "11.2 Functional Testing", False),
    ("11.3 ", "11.3 Integration Testing", False),
    ("11.4 ", "11.4 Manual Testing", False),
    ("11.5 ", "11.5 Automated Testing", False),
    ("11.6 ", "11.6 Quality Considerations", False),
    ("CHAPTER 12:", "Chapter 12: Deployment, Limitations and Future Enhancements", True),
    ("12.1 ", "12.1 Deployment Plan", False),
    ("12.2 ", "12.2 Production Configuration", False),
    ("12.3 ", "12.3 Current Limitations", False),
    ("12.4 ", "12.4 Future Enhancements", False),
    ("CHAPTER 13:", "Chapter 13: Conclusion and References", True),
    ("13.1 ", "13.1 Conclusion", False),
    ("13.2 ", "13.2 References", False),
]

FIGURE_ENTRIES = [
    ("Figure 6.1:", "Figure 6.1: Overall System Architecture Diagram of StayEase", False),
    ("Figure 6.2:", "Figure 6.2: Use Case Diagram for Guest, Tenant, and Property Owner Actors", False),
    ("Figure 6.3:", "Figure 6.3: Activity Diagram for Property Booking and Payment Verification", False),
    ("Figure 6.4:", "Figure 6.4: Data Flow Diagram \u2014 Level 0 (Context Diagram)", False),
    ("Figure 6.5:", "Figure 6.5: Data Flow Diagram \u2014 Level 1 (Process Decomposition)", False),
    ("Figure 9.1:", "Figure 9.1: Entity Relationship Diagram (ERD) for MongoDB Collections", False),
]

TABLE_ENTRIES = [
    ("Table 4.1:", "Table 4.1: Minimum Hardware Requirements", False),
    ("Table 4.2:", "Table 4.2: Software and Runtime Requirements", False),
    ("Table 5.1:", "Table 5.1: Verified Technology Stack Used in StayEase", False),
    ("Table 9.1:", "Table 9.1: Primary Database Entities and Collection Summary", False),
    ("Table 10.1:", "Table 10.1: Implemented Security Controls and Protection Mechanisms", False),
    ("Table 11.1:", "Table 11.1: Automated Test Coverage Areas Implemented in test/app.test.js", False),
]


def get_content_blocks():
    return [
        # CHAPTER 1
        ("h1", "CHAPTER 1: INTRODUCTION", False),
        ("h2", "1.1 Introduction to the Project"),
        ("p", "StayEase is a full-stack web-based property rental and booking platform built using Node.js, Express.js, MongoDB, and Embedded JavaScript (EJS) templates. The application enables visitors and registered users to discover available properties, filter stays by practical attributes, inspect room-categorized photography and geographic map coordinates, post reviews, and complete online bookings backed by Razorpay payment verification. Property owners can create, edit, and manage their own properties directly through authenticated web forms."),
        ("p", "In addition to its standard server-rendered web workflows, StayEase incorporates an optional server-side AI assistance layer powered by the Groq Cloud REST API via Axios. This assistance module supports natural-language search translation, grounded question answering on individual property pages, comparative property summaries, review note polishing, review sentiment summarization, and host draft generation, while retaining deterministic fallbacks whenever external AI services are unconfigured or unreachable."),
        ("h2", "1.2 Background"),
        ("p", "Digital accommodation discovery and short-term property booking have become essential across urban housing, student stays, and travel rentals. Conventional web portals typically rely on static multi-field query forms combined with manual listing creation workflows. While effective for basic catalog browsing, users often encounter fragmented search filters, inconsistent property descriptions, ambiguous pricing breakdowns prior to checkout, and race-condition hazards if date availability checks are not strictly verified on the server."),
        ("h2", "1.3 Problem Identification"),
        ("p", "An analysis of routine property discovery and online booking operations identifies several practical engineering challenges addressed in the StayEase implementation:"),
        ("bullets", [
            "Filter Composition Rigidity: Users frequently combine location keywords, minimum and maximum budgets, room configurations (BHK), furnishing preferences, property categories, and sorting orders simultaneously; poorly synchronized filters often discard prior criteria.",
            "Booking Integrity Risks: Client-side date and total amount calculations can be bypassed or stale if booking totals, taxes (18% GST), overlap conflicts, and payment gateway signatures are not recomputed and verified authoritatively on the backend.",
            "Unstructured Property Authoring: Property owners writing manual listings may omit vital specifications such as room count, furnishing status, or amenities without structured completeness guidance.",
            "Information Retrieval Friction: Prospective tenants often need rapid answers regarding amenities or guest sentiment across long descriptions and multiple reviews before committing to a booking."
        ]),
        ("h2", "1.4 Motivation"),
        ("p", "The primary motivation behind building StayEase is to engineer a reliable, production-deployable full-stack MVC web platform that solves real property rental workflows safely. The project demonstrates practical mastery of RESTful routing, persistent cloud session management, dual authentication (Local credentials plus Google OAuth 2.0), transactional payment verification with HMAC-SHA256 signatures, geospatial indexing via Mapbox, cloud image storage via Cloudinary, and graceful external API integration."),

        # CHAPTER 2
        ("h1", "CHAPTER 2: PROJECT OBJECTIVES AND SCOPE", False),
        ("h2", "2.1 Project Objectives"),
        ("p", "Based strictly on the implemented StayEase architecture and source modules, the objectives of the project are:"),
        ("bullets", [
            "To develop a structured Express.js MVC application integrating MongoDB Atlas for persistent storage of user accounts, property listings, guest reviews, reservations, and session state.",
            "To provide secure user onboarding and recovery supporting salted credential registration, email verification links, password reset tokens via Nodemailer, and Google OAuth 2.0 single sign-on.",
            "To deliver multi-criteria property search, 25-category icon browsing, dynamic sorting, tax-inclusive price previewing, and optional natural-language search interpretation.",
            "To enable property owners to publish listings featuring Cloudinary-hosted categorized room galleries, Mapbox geocoded coordinates, optional AI draft extraction, and a deterministic completeness score evaluator.",
            "To enforce server-authoritative reservation pricing (base rate plus 18% GST), concurrent overlap detection, Razorpay HMAC-SHA256 payment verification, and rule-based 1-hour pre-check-in cancellation refunds."
        ]),
        ("h2", "2.2 Scope of the Project"),
        ("p", "The current scope of StayEase encompasses public property exploration, registered guest interactions, and property owner listing management within a unified web application hosted on Vercel serverless infrastructure. Guests can search, compare up to four properties side by side, inspect neighborhood maps, read verified guest reviews, query a grounded property assistant, reserve properties via Razorpay checkout, and inspect or cancel their own bookings under the My Bookings view."),
        ("p", "To maintain factual boundaries, the current scope excludes dedicated administrative moderation panels, host-side incoming booking management dashboards, user profile editing screens, and live landlord payout settlements. Those components are explicitly documented under Current Limitations and Future Enhancements in Chapter 12."),

        # CHAPTER 3
        ("h1", "CHAPTER 3: EXISTING AND PROPOSED SYSTEM", False),
        ("h2", "3.1 Existing Approach"),
        ("p", "Traditional rental listing sites commonly rely on separate filter forms, static image uploads stored directly on local filesystems, basic CRUD forms without field completeness verification, and fragmented redirect chains for payment handling. Users wishing to evaluate multiple residences must manually inspect several pages and cross-verify tax breakdowns separately."),
        ("h2", "3.2 Limitations of Existing Approach"),
        ("bullets", [
            "Loss of Multi-Filter State: Selecting a category icon in conventional portals frequently resets active price budgets, location filters, or sort orders.",
            "Ephemeral File Uploads: Storing uploaded images on local web server disks fails in stateless serverless deployments where local filesystems are transient.",
            "Weak Reservation Guardrails: Reliance on client-calculated totals or unverified payment callbacks creates vulnerability to price tampering and double-booked dates.",
            "Lack of Guided Discovery and Drafting: Users face blank search bars and manual listing forms with minimal contextual guidance."
        ]),
        ("h2", "3.3 Proposed System"),
        ("p", "StayEase addresses these constraints through an integrated Express architecture backed by MongoDB Atlas and modular cloud services. Multi-criteria filters preserve form state across category clicks, sorting changes, and keyword searches via unified query-building helpers (buildListingFilterQuery). Uploaded images stream through Multer directly into Cloudinary CDN folders categorized by room area, while addresses are geocoded once during creation or update via Mapbox SDK."),
        ("p", "For bookings, StayEase computes total pricing strictly on the server (nights multiplied by nightly rate plus 18% GST), checks active confirmed and recent pending bookings for date overlap, verifies Razorpay HMAC-SHA256 signatures alongside Razorpay order amounts before confirmation, and falls back to automatic refund initiation if a concurrent confirmation wins first. Optional AI endpoints augment discovery, comparison, review drafting, and host listing preparation without blocking core workflows if external API keys are absent."),
        ("h2", "3.4 Benefits of the Proposed System"),
        ("bullets", [
            "Unified Hybrid Experience: Standard deterministic web workflows remain fully operational even when AI APIs are offline or unconfigured.",
            "Server-Authoritative Security: Joi payload validation, timing-safe Razorpay signature checks, Open Redirect filtering, and regex escaping harden core endpoints.",
            "Serverless Cloud Portability: Singleton database connection promise caching, 4 MB upload caps, and Mongo-backed sessions allow seamless execution on Vercel and Render.",
            "Transparent Booking Policies: Tax-inclusive toggles on explore cards and automated 1-hour pre-check-in refund logic establish clear pricing expectations."
        ]),

        # CHAPTER 4
        ("h1", "CHAPTER 4: FEASIBILITY AND REQUIREMENTS", False),
        ("h2", "4.1 Technical Feasibility"),
        ("p", "StayEase is built entirely upon mature, widely adopted open-source JavaScript technologies running on Node.js (>=22.0.0) and Express 4.19.2. MongoDB Atlas provides schema-flexible document storage compatible with Mongoose 8.5.1, while official SDKs exist for Razorpay, Cloudinary, Mapbox, and Google OAuth 2.0. The absence of heavy frontend bundler chains keeps build latency minimal and simplifies deployment on Node PaaS or serverless targets."),
        ("h2", "4.2 Operational Feasibility"),
        ("p", "End users require only a modern desktop or mobile web browser with JavaScript enabled to search properties, view interactive maps, complete checkout, or publish properties. Server administrators manage configuration solely through standard environment variables and can verify runtime health and database connectivity immediately using the dedicated GET /health endpoint."),
        ("h2", "4.3 Economic Feasibility"),
        ("p", "All core software components\u2014including Node.js, Express, Bootstrap, FontAwesome, EJS, Passport, and Mongoose\u2014are open-source and free of licensing charges. Cloud dependencies including MongoDB Atlas, Vercel Hobby/free tier, Render free blueprint tier, Cloudinary, Mapbox, Groq Cloud API, and Razorpay test sandbox allow full academic development, testing, and live demonstration with zero upfront capital cost."),
        ("h2", "4.4 Hardware Requirements"),
        ("table", ["Environment", "Component", "Minimum Specification"], [
            ("Development Workstation", "Processor", "Dual-core 64-bit x86/ARM processor (Intel i3 / Ryzen 3 or higher)"),
            ("Development Workstation", "Memory (RAM)", "4 GB minimum (8 GB recommended for Node.js + browser testing)"),
            ("Development Workstation", "Storage", "500 MB free disk space for source files and npm dependencies"),
            ("Production Hosting", "Runtime Container", "Serverless Function / Container supporting Node.js >= 22.0.0 (Vercel / Render)"),
            ("Client Access", "End-User Device", "Any desktop, tablet, or smartphone capable of running an HTTPS web browser"),
        ], [1.85, 1.50, 3.12], "Table 4.1: Minimum Hardware Requirements"),
        ("h2", "4.5 Software Requirements"),
        ("table", ["Category", "Software / Service", "Version / Purpose in Project"], [
            ("Runtime Environment", "Node.js", ">= 22.0.0 (specified in package.json engines)"),
            ("Web Framework", "Express.js", "^4.19.2 HTTP server, routing, and middleware pipeline"),
            ("Database Engine", "MongoDB Atlas / Local MongoDB", "Cloud document database connected via Mongoose ^8.5.1"),
            ("Templating & UI", "EJS, ejs-mate, Bootstrap 5", "Server-side HTML rendering (ejs ^3.1.10, Bootstrap 5.3.3 CDN)"),
            ("Version Control & Host", "Git, GitHub, Vercel", "Source control, repository hosting, and serverless deployment"),
            ("Web Browser", "Chrome, Edge, Firefox, or Safari", "ES6+ support for Fetch API, Mapbox GL JS, and Razorpay Checkout"),
        ], [1.62, 1.95, 2.90], "Table 4.2: Software and Runtime Requirements"),

        # CHAPTER 5
        ("h1", "CHAPTER 5: TECHNOLOGY STACK", False),
        ("h2", "5.1 Frontend Technologies"),
        ("p", "The user interface employs server-side rendering using EJS templates composed through ejs-mate layout inheritance (views/layouts/boilerplate.ejs). Responsive structural grids and interactive modal dialogs are powered by Bootstrap 5.3.3, augmented by FontAwesome 6.5.2 and Bootstrap Icons 1.11.3, Playfair Display and Plus Jakarta Sans web fonts, and custom hospitality CSS variables defined in public/css/style.css. Client scripts handle dynamic tax toggles, comparison bars, AJAX reservation checkout via checkout.razorpay.com, interactive Mapbox GL JS v3.5.1 maps (public/js/map.js), and asynchronous AI endpoints."),
        ("h2", "5.2 Backend Technologies"),
        ("p", "The server is structured in Node.js (>=22.0.0) using Express 4.19.2 organized into dedicated routes/, controllers/, models/, services/, and utils/ directories. Request bodies for properties and reviews are validated against Joi 17.13.3 schemas, while HTML forms use method-override 3.0.0 to issue HTTP PUT and DELETE actions. Session cookies are persisted using express-session 1.18.0 backed by connect-mongo 5.1.0 with flash alerts supplied via connect-flash 0.1.1. Authentication integrates passport 0.7.0, passport-local 1.0.0, passport-local-mongoose 8.0.0, and passport-google-oauth20 2.0.0."),
        ("h2", "5.3 Database and External Services"),
        ("p", "Application persistence relies on MongoDB Atlas accessed through Mongoose 8.5.1 ODM schemas (User, Listing, Review, and Reservation) alongside an encrypted connect-mongo sessions store. Media uploads pass through multer 1.4.5-lts.1 and multer-storage-cloudinary 4.0.0 to Cloudinary 2.3.0. Property locations are converted into GeoJSON Point coordinates using @mapbox/mapbox-sdk 0.16.0. Online payments, server order verification, and automated cancellation refunds interact with razorpay 2.9.6. Account verification and password recovery emails are dispatched using nodemailer 7.0.3 over Gmail SMTP, while optional natural-language features call the Groq Cloud REST API via axios 1.7.4."),
        ("h2", "5.4 Development and Deployment Tools"),
        ("p", "Local development uses dotenv 16.4.5 (loaded strictly outside production) and nodemon for auto-reloading. Automated verification runs via Node's native test runner (node --test test/*.test.js). Source versions are managed with Git and GitHub, deployed directly to Vercel production via vercel.json and native Express entrypoint export in app.js, with an additional render.yaml blueprint included for Render deployment."),
        ("table", ["Component", "Technology", "Purpose"], [
            ("Runtime & Core Server", "Node.js (>=22), Express (^4.19.2)", "HTTP request handling, REST routing, SSR, and error middleware"),
            ("Templating & Styling", "EJS (^3.1.10), ejs-mate (^4.0.0), Bootstrap 5.3.3", "Dynamic views, reusable layouts, responsive UI, modals, and forms"),
            ("Database & ODM", "MongoDB Atlas, Mongoose (^8.5.1)", "Document persistence, population, GeoJSON points, and post-delete hooks"),
            ("Session Management", "express-session (^1.18.0), connect-mongo (^5.1.0), connect-flash", "Encrypted persistent server sessions and one-time flash alerts"),
            ("Authentication", "Passport (^0.7.0), passport-local-mongoose (^8.0.0), passport-google-oauth20", "Salted local credential hashing and Google OAuth 2.0 sign-in"),
            ("Validation & Utilities", "Joi (^17.13.3), method-override, cookie-parser, dotenv", "Input validation, REST verb tunneling, cookie parsing, and dev config"),
            ("Media Storage", "Multer (^1.4.5-lts.1), Cloudinary (^2.3.0), multer-storage-cloudinary", "Categorized image upload filtering (4 MB cap) and CDN storage"),
            ("Geolocation & Maps", "@mapbox/mapbox-sdk (^0.16.0), Mapbox GL JS (v3.5.1)", "Forward geocoding to [lng, lat] and interactive map marker rendering"),
            ("Payment Gateway", "Razorpay Node SDK (^2.9.6), Razorpay Checkout JS", "Server order creation, HMAC-SHA256 verification, and refund issuance"),
            ("Email Delivery", "Nodemailer (^7.0.3)", "Sending email verification links and 1-hour password reset tokens"),
            ("AI Assistance Layer", "Axios (^1.7.4), Groq Cloud API (Llama 3.3)", "Optional NL search parsing, listing draft extraction, Q&A, and summaries"),
            ("Testing & Hosting", "Node Test Runner (node:test), Vercel, Render (render.yaml)", "Automated unit/EJS/HTTP smoke suite and serverless/PaaS production hosting"),
        ], [1.52, 2.35, 2.60], "Table 5.1: Verified Technology Stack Used in StayEase"),

        # CHAPTER 6
        ("h1", "CHAPTER 6: SYSTEM ARCHITECTURE AND WORKFLOW", False),
        ("h2", "6.1 System Architecture"),
        ("p", "StayEase follows a modular Three-Tier Model-View-Controller (MVC) architecture enhanced with a dedicated AI service facade (services/aiService.js) and cross-cutting security utilities (utils/). The Presentation Tier serves EJS templates and client-side Fetch handlers to the browser. The Application Server Tier runs inside app.js, enforcing session restoration, Passport deserialization, rate limiting, Joi schema checking, and ownership verification before invoking domain controllers. The Data Persistence and External Services Tier isolates MongoDB Atlas operations alongside cloud APIs for Cloudinary, Mapbox, Razorpay, SMTP email, and LLM inference."),
        ("diagram", "fig_1_system_architecture.png", "Figure 6.1: Overall System Architecture Diagram of StayEase", 5.6),
        ("h2", "6.2 Request and Response Flow"),
        ("p", "Every inbound HTTP request enters app.js, where trust proxy (level 1), URL-encoded/JSON body parsers, _method query overrides, static asset serving (public/), and lazy database connection middleware (connectDatabase()) execute sequentially. Session state is hydrated from MongoDB via connect-mongo, followed by Passport initialization and global res.locals injection (currUser, flash messages, razorpayKeyId, and isGoogleAuthEnabled)."),
        ("p", "Requests then dispatch to one of five mounted routers: /listings, /listings/:id/reviews, /reservations, /api/ai, or / (user authentication routes). Asynchronous handlers wrapped in wrapAsync forward rejected promises to the centralized Express error handler, which performs content negotiation using wantsJson(req) to return structured JSON for API/AJAX requests or render views/listings/error.ejs for browser navigation."),
        ("h2", "6.3 User Workflow"),
        ("p", "As illustrated in Figure 6.2, unauthenticated visitors can browse all properties, combine location/budget/BHK/furnishing filters, use natural-language AI search, inspect categorized room galleries and maps, ask factual AI questions about a property, compare properties side by side, and register or log in locally or via Google OAuth. Once authenticated, tenants unlock booking checkout via Razorpay, review submission/enhancement, own-review deletion, and booking management/cancellation under My Bookings."),
        ("diagram", "fig_2_use_case.png", "Figure 6.2: Use Case Diagram for Guest, Tenant, and Property Owner Actors", 5.2),
        ("h2", "6.4 Property Owner Workflow"),
        ("p", "Authenticated users acting as property hosts navigate to /listings/new, where they may optionally enter a natural-language summary into the AI Property Assistant (/api/ai/generate-listing) to populate form fields before manual review. Upon submission, Multer streams up to one main cover photo and ten additional room-categorized photos to Cloudinary, Joi validates the request body, and Mapbox geocodes the address into GeoJSON coordinates saved on the Listing document. Owners can later open /listings/:id/edit (protected by isOwner middleware) to update attributes, inspect their deterministic quality score via /api/ai/check-listing, append room images, or delete the property."),
        ("h2", "6.5 Booking Workflow"),
        ("p", "The reservation workflow guarantees server-authoritative pricing and concurrency safety. Figure 6.3 details each decision point from date entry through Razorpay order generation, HMAC-SHA256 verification, and double-booking conflict recovery. Figures 6.4 and 6.5 present the Level 0 Context Diagram and Level 1 Process Data Flow Diagram tracing how entities interact with Processes 1.0\u20135.0 and MongoDB Data Stores D1\u2013D5."),
        ("diagram", "fig_3_activity_booking.png", "Figure 6.3: Activity Diagram for Property Booking and Payment Verification", 4.9),
        ("diagram", "fig_5_dfd_level0.png", "Figure 6.4: Data Flow Diagram \u2014 Level 0 (Context Diagram)", 5.3),
        ("diagram", "fig_6_dfd_level1.png", "Figure 6.5: Data Flow Diagram \u2014 Level 1 (Process Decomposition)", 5.3),
        ("h2", "6.6 Deployment Architecture"),
        ("p", "StayEase is architected to run both as a traditional Node process (npm start executing app.listen when run as main module) and as an exported Express handler (module.exports = app) for Vercel serverless functions configured via vercel.json. Because serverless runtimes spin up across isolated invocations, app.js caches a global database connection promise (globalThis.__stayeaseDbPromise) and awaits readiness on cold-start requests before session and router handling. Media binaries bypass serverless disks entirely by streaming directly to Cloudinary within Vercel's 4.5 MB payload boundary (enforced via Multer's 4 MB file size cap)."),

        # CHAPTER 7
        ("h1", "CHAPTER 7: FUNCTIONAL MODULES \u2013 USER FEATURES", False),
        ("h2", "7.1 User Registration and Email Verification"),
        ("p", "Local signup is handled by GET /signup and POST /signup in routes/user.js and controllers/users.js. Input validation enforces normalized lowercase email, non-empty username, minimum 6-character password, password confirmation matching, and duplicate-email rejection. User.register() via passport-local-mongoose creates salted password hashes, generates a random 20-byte cryptographic verificationToken with a 24-hour expiry, dispatches a verification email via Nodemailer when configured, and establishes an immediate login session. Visiting GET /verify-email/:token marks isVerified as true when valid."),
        ("h2", "7.2 Authentication, Google OAuth, and Password Recovery"),
        ("p", "Local login via POST /login uses Passport's LocalStrategy alongside saveRedirectUrl middleware, honoring an optional Remember Me checkbox (extending session cookie maxAge to 30 days) and safely sanitizing redirect targets via sanitizeRedirectUrl(). Google Sign-In (/auth/google and /auth/google/callback) is dynamically enabled when GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET exist; it matches existing users by email or googleId, auto-generates unique usernames for new profiles, and safely migrates legacy plain-string name fields using applyGoogleProfileToUser(). Password recovery routes (/forgot-password and /reset-password/:token) issue 1-hour hex tokens via email and apply new passwords via user.setPassword()."),
        ("h2", "7.3 Property Discovery, Filtering, Sorting, and Search"),
        ("p", "The catalog route GET /listings renders views/listings/index.ejs using buildListingFilterQuery(req.query). Supported practical parameters include case-insensitive location/title/country/description matching, minimum and maximum budget constraints (automatically swapping inverted bounds), bedrooms selection (with 3+ BHK mapped to MongoDB $gte), furnishing match, 25 category IDs (1\u201326 excluding 13) mapped across numeric IDs and text keywords via buildCategoryCondition(), amenities matching, and sorting (price_asc, price_desc, or newest). Users can also trigger quick title searches (GET /listings/search), natural-language searches (GET /listings/ai-search) rendering interpreted preference tags, and a dynamic client-side +18% tax toggle."),
        ("h2", "7.4 Property Details, Gallery, Map, and AI Tools"),
        ("p", "Visiting GET /listings/:id populates associated reviews (with authors) and host details, rendering views/listings/show.ejs. Properties with multiple room-categorized photos display an interactive mosaic showcase, category filter pills (Living Room, Bedroom, Bathroom, Kitchen, etc.), and a Bootstrap preview lightbox modal, while single-cover properties render cleanly with fallback to /images/placeholder.png. Interactive Mapbox GL JS rendering plots property coordinates with safe HTML popup labels. Users can also query a property-specific AI Q&A assistant (POST /api/ai/property-chat), compare 2\u20134 properties side by side (POST /api/ai/compare-properties), and fetch personalized recommendations (GET /api/ai/recommendations). Note that fine-print scanning (/api/ai/scan-fine-print) and neighborhood insights (/api/ai/neighborhood-insights) exist at the backend API tier in routes/ai.js, though they are not currently invoked by show.ejs."),
        ("h2", "7.5 Property Reviews and Sentiment Insights"),
        ("p", "Authenticated users can submit 1\u20135 star ratings and comments via POST /listings/:id/reviews (validated by Joi reviewSchema) or delete their own reviews via DELETE /listings/:id/reviews/:reviewId (enforced by isReviewAuthor). An interactive review enhancer (POST /api/ai/enhance-review) polishes brief guest notes into complete review prose, while POST /api/ai/summarize-reviews auto-generates a concise two-sentence sentiment overview whenever a property has at least one review."),
        ("h2", "7.6 Booking Checkout, Payment Verification, and Cancellation"),
        ("p", "Tenants initiate bookings directly from the sticky booking sidebar on /listings/:id or the standalone checkout view GET /reservations/new/:id. Client calculations preview subtotal and 18% GST before POST /reservations authoritatively recalculates pricing on the server, checks date overlap against confirmed bookings and active pending orders under 10 minutes old, stores a pending Reservation document, and opens Razorpay Checkout. After payment, POST /reservations/verify-payment verifies the HMAC-SHA256 signature, validates order currency (INR) and paise amount via Razorpay's API, guards against concurrent confirmed overlaps (issuing automatic refunds on HTTP 409 conflict), and marks the reservation confirmed before redirecting to /reservations/success. Guests inspect active and past stays via GET /reservations/my-reservations and may invoke POST /reservations/:id/cancel, which applies a 100% refund rule within 1 hour of booking (prior to check-in) or non-refundable policy thereafter."),

        # CHAPTER 8
        ("h1", "CHAPTER 8: FUNCTIONAL MODULES \u2013 PROPERTY MANAGEMENT", False),
        ("h2", "8.1 Property Creation and AI Listing Assistance"),
        ("p", "Authenticated hosts create properties via GET /listings/new and POST /listings. The creation view includes an optional AI Property Assistant (POST /api/ai/generate-listing) allowing owners to paste an informal property summary; aiService.js extracts structured fields (title, description, price, location, category, bedrooms, furnishing, amenities, highlights) into a preview panel without auto-submitting, preserving human control."),
        ("h2", "8.2 Categorized Multi-Image Upload and Cloudinary Storage"),
        ("p", "Property creation and editing accept multipart/form-data handled by Multer configured with CloudinaryStorage (folder stayease_DEV, allowed formats png, jpg, jpeg, webp, max 4 MB per file). Hosts may upload one primary cover image (listing[image]) plus up to ten room-tagged images (listing[images] paired with listing[imageCategories] dropdown values such as Living Room, Bedroom, Kitchen, Exterior, or Balcony). If no cover photo is supplied, the server promotes the first additional image or assigns a default stock cover URL."),
        ("h2", "8.3 Location Geocoding and Spatial Data Persistence"),
        ("p", "During POST /listings and whenever a listing's location string changes or lacks valid geometry during PUT /listings/:id, controllers/listings.js calls geocodeLocation() using @mapbox/mapbox-sdk forward geocoding. Returned coordinates [longitude, latitude] are persisted in the GeoJSON geometry field, falling back cleanly to default Indian coordinates when MAP_TOKEN is unavailable or geocoding fails."),
        ("h2", "8.4 Property Editing, Completeness Evaluation, and Deletion"),
        ("p", "Property updates (GET /listings/:id/edit and PUT /listings/:id) and deletions (DELETE /listings/:id) are strictly gated by isOwner middleware ensuring only the owning user can modify or delete a listing. The edit page runs an interactive completeness evaluation via POST /api/ai/check-listing, calling deterministic rules in evaluateListingQuality() to compute a 0\u2013100% score across title length (15 pts), description depth (25 pts), valid price (15 pts), location/country (15 pts), category (10 pts), bedrooms (10 pts), and amenities (10 pts). Deleting a listing triggers a Mongoose post('findOneAndDelete') hook removing linked Review records and pulling dangling references from User.viewedProperties."),
        ("h2", "8.5 Absence of Dedicated Host Booking Dashboard and Admin Panel"),
        ("p", "Based on source-code inspection, property management currently centers on listing CRUD, image tagging, and completeness evaluation. Neither a dedicated host portal displaying incoming tenant reservations per owned property nor a site-wide administrator moderation panel exists in the current implementation."),

        # CHAPTER 9
        ("h1", "CHAPTER 9: DATABASE DESIGN AND DATA MANAGEMENT", False),
        ("h2", "9.1 Database Overview"),
        ("p", "StayEase utilizes MongoDB Atlas as its primary document-oriented database, interfaced via Mongoose 8.5.1 ODM. The application defines four core Mongoose models in models/ (User, Listing, Review, and Reservation), while express-session persists serialized HTTP session payloads in a dedicated MongoDB sessions collection managed by connect-mongo with cryptographic encryption."),
        ("h2", "9.2 Main Data Entities"),
        ("table", ["Entity (Model)", "Primary Fields & Types", "Purpose in System"], [
            ("User\n(models/user.js)", "_id (PK), email (unique), username, name {givenName, familyName}, googleId (unique sparse), hash/salt, isVerified, verificationToken, resetPasswordToken, searchHistory, viewedProperties[], preferences", "Stores registered user identities, salted passwords, OAuth IDs, verification/reset tokens, and optional search preferences."),
            ("Listing\n(models/listing.js)", "_id (PK), title, description, image {url, filename}, images [{url, filename, category}], price, location, country, reviews[] (FK), owner (FK), geometry GeoJSON Point, category, bedrooms, furnishing, amenities[], highlights[]", "Represents rental properties, categorized room photography, spatial map points, pricing, amenities, and owner/review references."),
            ("Review\n(models/review.js)", "_id (PK), comment, rating (Number min 1 max 5), createdAt (Date.now), author (FK -> User)", "Captures verified user ratings and textual guest feedback linked to listings and authors."),
            ("Reservation\n(models/reservation.js)", "_id (PK), listing (FK), user (FK), checkIn, checkOut, numberOfGuests, totalPrice, status (enum: pending, confirmed, failed, cancelled), orderId, paymentId, paymentVerifiedAt, cancelledAt, refundAmount, cancellationFee, refundId, refundStatus, timestamps", "Tracks booking lifecycles, server-calculated GST totals, Razorpay order/payment audits, overlap queries, and refund states."),
            ("Session\n(connect-mongo)", "_id, session (encrypted payload), expires (TTL index)", "Persists serialized Passport authentication state and connect-flash messages across stateless requests."),
        ], [1.48, 2.69, 2.30], "Table 9.1: Primary Database Entities and Collection Summary"),
        ("h2", "9.3 Database Relationships"),
        ("p", "As depicted in Figure 9.1, StayEase establishes five one-to-many document relationships using MongoDB ObjectId references: one User owns many Listings (Listing.owner); one User authors many Reviews (Review.author); one Listing aggregates many Review IDs (Listing.reviews[]); one User creates many Reservations (Reservation.user); and one Listing is referenced across many Reservations (Reservation.listing). Additionally, User.viewedProperties stores an array of viewed Listing ObjectIds."),
        ("diagram", "fig_4_er_diagram.png", "Figure 9.1: Entity Relationship Diagram (ERD) for MongoDB Collections", 5.5),
        ("h2", "9.4 Data Validation and Integrity"),
        ("p", "Data consistency relies on three coordinated defenses: Joi validation schemas (schema.js) verify request shapes prior to controller execution; Mongoose schema rules enforce required properties, enumerations (e.g., Reservation status, GeoJSON type 'Point'), and rating bounds (1\u20135); and compound indexes on Reservation ({ listing: 1, status: 1, checkIn: 1, checkOut: 1 } and { user: 1, createdAt: -1 }) optimize conflict detection and booking history queries. Furthermore, listingSchema.post('findOneAndDelete') guarantees referential cleanup by deleting child reviews and purging references from User.viewedProperties."),
        ("h2", "9.5 Database Configuration"),
        ("p", "Database connectivity is configured via process.env.ATLASDB_URL (falling back to local 127.0.0.1 MongoDB only in non-production environments). Inside app.js, connectDatabase() employs a 15-second server selection timeout and stores an in-flight connection promise on globalThis.__stayeaseDbPromise for serverless reuse. In production, if ATLASDB_URL is momentarily unreachable, GET /listings renders a graceful dbUnavailable notice while /health accurately reports mongoose.connection.readyState."),

        # CHAPTER 10
        ("h1", "CHAPTER 10: SECURITY, VALIDATION AND ERROR HANDLING", False),
        ("h2", "10.1 Authentication and Authorization"),
        ("p", "Route protection is enforced through layered Express middleware in utils/middleware.js. isLoggedIn checks req.isAuthenticated() and req.user presence, returning HTTP 401 JSON for API/Ajax callers or saving sanitized GET paths before redirecting web users to /login. Resource modification endpoints verify ObjectId validity, enforce isOwner (comparing listing.owner._id with req.user._id) on property edits/deletes, enforce isReviewAuthor on review deletions, and strictly match reservation.user against req.user._id prior to payment verification, confirmation display, or cancellation."),
        ("h2", "10.2 Password Protection"),
        ("p", "User passwords are never stored in plaintext. passport-local-mongoose salts and hashes local credentials via PBKDF2-SHA256 before persistence, and signup/reset controllers require a minimum length of 6 characters. Email verification and password reset links use cryptographically random 20-byte tokens generated by Node's crypto.randomBytes() with strict database expiration timestamps (24 hours for verification and 1 hour for password resets)."),
        ("h2", "10.3 Google OAuth Security"),
        ("p", "Google OAuth 2.0 integration is guarded by runtime environment checks (GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET) and configured with proxy: true behind app.set('trust proxy', 1) so HTTPS callback URLs resolve properly behind reverse proxies. Email addresses returned by Google are validated and normalized prior to lookup, legacy plain-string user names are upgraded cleanly using user.set(), and post-login redirects are sanitized via sanitizeRedirectUrl() to block open-redirect vectors such as external URLs or protocol-relative // paths."),
        ("h2", "10.4 API Validation and Payment Verification"),
        ("p", "All dynamic search and filter inputs pass through escapeRegex() before building MongoDB RegExp objects, preventing invalid regex syntax crashes or regex-injection bugs. AI and authentication endpoints implement sliding-window rate limiting via createRateLimiter() (maximum 30 requests per 15 minutes for auth routes and 60 requests per 15 minutes for /api/ai/*). Booking checkout never trusts client prices: POST /reservations computes subtotal + 18% GST server-side, while POST /reservations/verify-payment applies constant-time comparison (crypto.timingSafeEqual) on HMAC-SHA256 signatures and verifies remote order amount and INR currency."),
        ("table", ["Security Mechanism", "Implementation Location", "Threat / Risk Mitigated"], [
            ("Salted Password Hashing", "models/user.js (passport-local-mongoose)", "Protects stored passwords against rainbow tables and credential leaks"),
            ("Ownership & Session Guards", "utils/middleware.js, controllers/reservations.js", "Prevents unauthorized property edits, review deletes, or booking tampering"),
            ("Session Cookie Hardening", "app.js (httpOnly, sameSite: 'lax', secure in prod)", "Defends session cookies against XSS theft and cross-site forgery"),
            ("Open Redirect Sanitization", "utils/helpers.js (sanitizeRedirectUrl)", "Prevents malicious external redirection after local or Google login"),
            ("Joi & RegExp Escaping", "schema.js, utils/helpers.js (escapeRegex)", "Rejects malformed payloads and prevents regex crash/injection errors"),
            ("Constant-Time HMAC Check", "controllers/reservations.js (timingSafeEqual)", "Prevents payment signature spoofing and timing side-channel leaks"),
            ("Sliding-Window Rate Limiter", "utils/rateLimiter.js (routes/user.js, routes/ai.js)", "Throttles brute-force auth guesses and excessive AI API consumption"),
            ("Client Output Escaping", "escapeIndexHtml / escapeShowHtml / escapeMapHtml", "Prevents DOM XSS when rendering user data, maps, or AI responses"),
        ], [1.72, 2.25, 2.50], "Table 10.1: Implemented Security Controls and Protection Mechanisms"),
        ("h2", "10.5 Environment Variables and Deployment Security"),
        ("p", "Sensitive credentials\u2014including ATLASDB_URL, SECRET, MAP_TOKEN, CLOUD_NAME, CLOUD_API_KEY, CLOUD_API_SECRET, RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, EMAIL_USER, EMAIL_PASS, and AI_API_KEY\u2014are injected exclusively via runtime environment variables and excluded from source commits via .gitignore and .vercelignore. Session data stored in MongoDB Atlas is further encrypted using the SECRET key configured in connect-mongo."),
        ("h2", "10.6 Error Handling"),
        ("p", "Asynchronous controllers are wrapped via utils/wrapAsync.js so unhandled rejections propagate into app.js's global error middleware. The handler translates MulterError (including 4 MB LIMIT_FILE_SIZE), Mongoose CastError (mapped cleanly to HTTP 404), and ValidationError (HTTP 400). In production, internal 500+ error details are logged server-side and replaced with a generic message to avoid stack-trace exposure, rendering either structured JSON (when wantsJson(req) is true) or views/listings/error.ejs."),

        # CHAPTER 11
        ("h1", "CHAPTER 11: TESTING AND QUALITY ASSURANCE", False),
        ("h2", "11.1 Purpose of Testing"),
        ("p", "Testing ensures that every functional path\u2014from query filtering and EJS template rendering to Razorpay HMAC validation and auth boundaries\u2014operates deterministically and handles malformed input or unavailable external services cleanly without server crashes."),
        ("h2", "11.2 Functional Testing"),
        ("p", "Functional verification examines discrete controller and helper behaviors against StayEase business rules: enforcing date validation constraints (blocking past dates, same-day check-out, and bookings beyond one year), verifying authoritative 18% GST pricing calculations, verifying exact 1-hour pre-check-in full refund vs non-refundable cancellation calculation, checking Joi acceptance of single and array fields, and confirming multi-filter MongoDB query construction."),
        ("h2", "11.3 Integration Testing"),
        ("p", "Integration checks instantiate the real Express application instance exported by app.js over an ephemeral local HTTP socket (with SKIP_MONGO_STORE enabled for isolated runs) to verify route wiring, /health JSON readiness payloads, root redirect behavior, login and contact page rendering, static asset availability, 401 JSON enforcement on protected booking routes, and differentiated 404 HTML versus JSON error responses."),
        ("h2", "11.4 Manual Testing"),
        ("p", "Interactive browser testing validates end-to-end user journeys that span external providers and client-side UI scripts, including Google OAuth consent callback flows, Cloudinary multi-image form uploads, Mapbox GL JS pin rendering, Razorpay test checkout modal callbacks, responsive layouts across desktop and mobile viewports, and live verification against the deployed Vercel production environment."),
        ("h2", "11.5 Automated Testing"),
        ("p", "Automated testing is implemented in test/app.test.js using Node.js's built-in node:test and node:assert/strict framework (executed via npm test). Rather than mocking application logic away, the test suite imports live controllers, models, schemas, and all 14 EJS view files directly to detect syntax or regression issues early."),
        ("table", ["Test Category", "Verified Modules / Functions", "Aspect Validated"], [
            ("OAuth Legacy Compatibility", "app.applyGoogleProfileToUser, User model", "Upgrading legacy string name values to structured name objects"),
            ("Deployment Readiness", "vercel.json, app.js export", "Verifies valid Vercel schema and Express function export"),
            ("Input & URL Security", "escapeRegex, sanitizeRedirectUrl, wantsJson, normalizeStringList", "Regex safety, open-redirect blocking, and CSV/array flattening"),
            ("Validation Schemas", "schema.js (listingSchema)", "Single-string vs array handling for imageCategories and amenities"),
            ("Catalog Filter Builder", "buildListingFilterQuery, buildCategoryCondition", "Inverted budget swapping, 3+ BHK $gte query, category keyword maps"),
            ("Reservation & Payment Logic", "validateDates, computeServerPrice, verifyRazorpaySignature, calculateCancellationPolicy", "Date range checks, 18% GST pricing, HMAC verification, 1-hour refund rules"),
            ("Model & AI Helpers", "Review, Reservation models, evaluateListingQuality, createRateLimiter", "Timestamp defaults, completeness scoring (0\u2013100), and 429 rate thresholds"),
            ("View & HTTP Smoke Suite", "All 14 EJS views + live Express server over HTTP", "Template compilation without errors and HTTP status/route checks"),
        ], [1.72, 2.38, 2.37], "Table 11.1: Automated Test Coverage Areas Implemented in test/app.test.js"),
        ("h2", "11.6 Quality Considerations"),
        ("p", "StayEase prioritizes graceful degradation across external integrations: missing MAP_TOKEN credentials render a safe unavailability banner rather than throwing uncaught client errors; unavailable AI APIs trigger structured deterministic fallbacks for search, comparisons, review enhancement, and sentiment text; and serverless database connection stalls surface a helpful retry notice instead of blank 500 screens."),

        # CHAPTER 12
        ("h1", "CHAPTER 12: DEPLOYMENT, LIMITATIONS AND FUTURE ENHANCEMENTS", False),
        ("h2", "12.1 Deployment Plan"),
        ("p", "The StayEase source code is maintained in a public GitHub repository and deployed to Vercel production via its native Express serverless runtime detection configured with vercel.json. Production pushes trigger automated dependency installation and serverless bundling. An equivalent PaaS blueprint (render.yaml) is maintained in the repository root defining npm install, npm start, and /health readiness checks for portability across cloud platforms."),
        ("h2", "12.2 Production Configuration"),
        ("p", "Production operation activates strict environment settings (NODE_ENV=production): dotenv local file loading is disabled so all configuration arrives securely through host environment variables; session cookies set secure: true behind app.set('trust proxy', 1); error middleware masks raw 5xx stack details from users; and MongoStore establishes direct Atlas connection pooling for persistent sessions. Health probes inspect /health returning JSON state metrics without exposing secrets."),
        ("h2", "12.3 Current Limitations"),
        ("p", "An objective review of the current codebase reveals the following boundaries:"),
        ("bullets", [
            "Absence of Host Reservation Management View: Property owners can edit or delete owned properties, but do not yet have a dedicated dashboard listing incoming tenant bookings for their properties.",
            "No Separate Administrator Role or Panel: Platform-wide content moderation, user management, and analytics views are not implemented in the current release.",
            "Per-Instance In-Memory Rate Limiting: utils/rateLimiter.js tracks request windows in process memory, which resets across independent serverless function containers.",
            "No User Profile Editing Screen: Registered users manage login, password resets, and their bookings list without a dedicated profile or preference update form.",
            "Partial UI Wiring for Secondary AI Endpoints: While /api/ai/scan-fine-print and /api/ai/neighborhood-insights exist in backend routes and aiService.js, views/listings/show.ejs currently exposes only Property Chat, Review Enhancement, and Review Summarization widgets."
        ]),
        ("h2", "12.4 Future Enhancements"),
        ("bullets", [
            "Owner Booking Dashboard: Build a host-scoped reservation overview enabling owners to inspect upcoming stays, guest counts, and payout summaries per owned listing.",
            "Role-Based Admin Console: Introduce an administrator role with verified moderation tools for property approvals, review oversight, and operational metrics.",
            "Distributed Redis Rate Limiting: Replace in-memory hit maps with a shared Redis store (such as Upstash) for synchronized global throttling across serverless instances.",
            "Fine-Print and Neighborhood UI Integration: Surface the already-implemented /api/ai/scan-fine-print and /api/ai/neighborhood-insights endpoints directly within property detail views.",
            "User Profile and Wishlist Management: Add profile management screens and wishlist toggles persisting User.preferences and viewedProperties directly."
        ]),

        # CHAPTER 13
        ("h1", "CHAPTER 13: CONCLUSION AND REFERENCES", False),
        ("h2", "13.1 Conclusion"),
        ("p", "StayEase successfully demonstrates the engineering and cloud deployment of a complete, full-stack property rental and booking web platform built with Node.js, Express, MongoDB Atlas, and EJS. By combining dependable MVC workflows\u2014multi-criteria search and filtering, room-categorized Cloudinary galleries, Mapbox geospatial visualization, dual local and Google OAuth authentication, server-authoritative Razorpay checkout with HMAC-SHA256 verification, and 1-hour cancellation refund enforcement\u2014with optional contextual AI assistance, the system achieves strong security, maintainability, and usability while laying a clear foundation for future host-analytics and administrative extensions."),
        ("h2", "13.2 References"),
        ("refs", [
            "[1] Node.js Official Documentation, OpenJS Foundation. https://nodejs.org/en/docs",
            "[2] Express.js Web Application Framework Guide. https://expressjs.com/",
            "[3] MongoDB Atlas & Server Manual. https://www.mongodb.com/docs/",
            "[4] Mongoose Object Data Modeling (ODM) Documentation. https://mongoosejs.com/docs/",
            "[5] Embedded JavaScript (EJS) Templating Language. https://ejs.co/",
            "[6] Bootstrap v5.3 Frontend Framework Documentation. https://getbootstrap.com/docs/5.3/",
            "[7] Passport.js Authentication Middleware & Google OAuth 2.0 Strategy. https://www.passportjs.org/docs/",
            "[8] Joi Schema Description and Data Validation. https://joi.dev/api/",
            "[9] Cloudinary Node.js SDK & Multer Integration. https://cloudinary.com/documentation",
            "[10] Mapbox GL JS & Mapbox Geocoding API Documentation. https://docs.mapbox.com/",
            "[11] Razorpay Payment Gateway API & Signature Verification Docs. https://razorpay.com/docs/",
            "[12] Nodemailer SMTP Transport Documentation. https://nodemailer.com/",
            "[13] Groq Cloud REST API & Llama 3.3 Developer Documentation. https://console.groq.com/docs",
            "[14] Vercel Serverless Express Deployment Documentation. https://vercel.com/docs/frameworks/backend/express",
        ])
    ]


# ==============================================================================
# RENDERER A: EDITABLE MICROSOFT WORD (.DOCX)
# ==============================================================================
def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=65, bottom=65, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="6B7280", sz="4"):
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    ))


def add_bottom_border(paragraph, color="1B365D", sz="8"):
    pPr = paragraph._p.get_or_add_pPr()
    pPr.append(parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color}"/>'
        f'</w:pBdr>'
    ))


def add_field(run, field_str):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_str))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def render_docx(page_map):
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11.0)
    normal.font.color.rgb = DOCX_BLACK
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.widow_control = True

    h1 = doc.styles["Heading 1"]
    h1.font.name = "Times New Roman"
    h1.font.size = Pt(15.0)
    h1.font.bold = True
    h1.font.color.rgb = DOCX_NAVY
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(4)
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    h2.font.name = "Times New Roman"
    h2.font.size = Pt(12.5)
    h2.font.bold = True
    h2.font.color.rgb = DOCX_BLACK
    h2.paragraph_format.space_before = Pt(7)
    h2.paragraph_format.space_after = Pt(2.5)
    h2.paragraph_format.keep_with_next = True

    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Inches(0.78)
    section.bottom_margin = Inches(0.78)
    section.left_margin = Inches(0.95)
    section.right_margin = Inches(0.85)
    section.different_first_page_header_footer = True

    # Running Header & Footer (Pages 2+)
    hp = section.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.space_after = Pt(2)
    hr = hp.add_run("StayEase \u2014 MCA Project Synopsis (25VC352)")
    hr.font.name = "Times New Roman"
    hr.font.size = Pt(9.5)
    hr.font.italic = True
    hr.font.color.rgb = DOCX_MUTED
    add_bottom_border(hp, color="CBD5E1", sz="4")

    ftbl = section.footer.add_table(rows=1, cols=2, width=Inches(6.47))
    ftbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c_left, c_right = ftbl.rows[0].cells
    c_left.width, c_right.width = Inches(4.77), Inches(1.70)
    pl = c_left.paragraphs[0]
    pl.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pl.paragraph_format.space_after = Pt(0)
    rl = pl.add_run("StayEase: A Web-Based Property Rental and Booking Platform")
    rl.font.name, rl.font.size, rl.font.color.rgb = "Times New Roman", Pt(9.0), DOCX_MUTED

    pr = c_right.paragraphs[0]
    pr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pr.paragraph_format.space_after = Pt(0)
    for txt in ["Page ", None, " of ", None]:
        rr = pr.add_run()
        rr.font.name, rr.font.size, rr.font.color.rgb = "Times New Roman", Pt(9.0), DOCX_MUTED
        if txt is not None:
            rr.text = txt
        elif pr.text.endswith("Page "):
            add_field(rr, "PAGE")
        else:
            add_field(rr, "NUMPAGES")

    ftbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:bottom w:val="none"/><w:left w:val="none"/><w:right w:val="none"/>'
        f'<w:insideH w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    ))

    # Cover Page (Exact 14-item sequence)
    def cov_line(text, size=12, bold=False, italic=False, color=DOCX_BLACK, after=4, before=0):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        r.font.name, r.font.size, r.font.bold, r.font.italic, r.font.color.rgb = (
            "Times New Roman", Pt(size), bold, italic, color
        )
        return p

    cov_line("ABES ENGINEERING COLLEGE", size=17, bold=True, color=DOCX_NAVY, after=4)
    if os.path.exists(LOGO_PATH):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(2)
        p_logo.paragraph_format.space_after = Pt(6)
        p_logo.add_run().add_picture(LOGO_PATH, width=Inches(1.1))

    cov_line("Ghaziabad, Uttar Pradesh", size=12, bold=True, after=3)
    cov_line("Affiliated to Dr. A.P.J. Abdul Kalam Technical University (AKTU), Uttar Pradesh",
             size=11, italic=True, color=DOCX_MUTED, after=12)
    p_syn = cov_line("PROJECT SYNOPSIS", size=15, bold=True, color=DOCX_NAVY, after=10)
    add_bottom_border(p_syn, color="1B365D", sz="8")
    cov_line("StayEase", size=22, bold=True, color=DOCX_BLACK, after=4, before=8)
    cov_line("A Web-Based Property Rental and Booking Platform", size=14, bold=True, color=DOCX_NAVY, after=10)
    cov_line("Submitted in partial fulfilment of the requirements for the degree of\nMaster of Computer Applications",
             size=11.5, italic=True, after=6)
    cov_line("Department of Computer Applications", size=12.5, bold=True, after=12)
    cov_line("Submitted by:", size=12, bold=True, color=DOCX_NAVY, after=6)

    stbl = doc.add_table(rows=len(STUDENT_ROWS), cols=2)
    stbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(stbl, color="6B7280", sz="4")
    for idx, (lbl, val) in enumerate(STUDENT_ROWS):
        c0, c1 = stbl.rows[idx].cells[0], stbl.rows[idx].cells[1]
        c0.width, c1.width = Inches(2.2), Inches(3.2)
        set_cell_shading(c0, "F3F4F6")
        set_cell_margins(c0, top=55, bottom=55, left=110, right=110)
        set_cell_margins(c1, top=55, bottom=55, left=110, right=110)
        for c, t, b in [(c0, lbl, True), (c1, val, False)]:
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(t)
            r.font.name, r.font.size, r.font.bold = "Times New Roman", Pt(11), b

    cov_line("Under the Guidance of:", size=12, bold=True, color=DOCX_NAVY, after=4, before=14)
    cov_line("Mr. Chirag Jain", size=12.5, bold=True, after=2)
    cov_line("Faculty Member, Department of Computer Applications", size=11, italic=True, after=12)
    cov_line("Academic Session: 2026\u20132027", size=12, bold=True, color=DOCX_NAVY, after=0)
    doc.add_page_break()

    # Helper for TOC / Index tables
    def docx_index_table(title, entries, col_title, space_before=2):
        pt = doc.add_paragraph()
        pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pt.paragraph_format.space_before = Pt(space_before)
        pt.paragraph_format.space_after = Pt(6)
        pt.paragraph_format.keep_with_next = True
        rt = pt.add_run(title)
        rt.font.name, rt.font.size, rt.font.bold, rt.font.color.rgb = "Times New Roman", Pt(14.5), True, DOCX_NAVY
        add_bottom_border(pt, color="1B365D", sz="8")

        tbl = doc.add_table(rows=len(entries) + 1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(tbl, color="D1D5DB", sz="4")
        tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        for j, (hdr_t, w, al) in enumerate([(col_title, 5.52, WD_ALIGN_PARAGRAPH.LEFT), ("Page No.", 0.95, WD_ALIGN_PARAGRAPH.RIGHT)]):
            c = tbl.rows[0].cells[j]
            c.width = Inches(w)
            set_cell_shading(c, "1B365D")
            set_cell_margins(c, top=42, bottom=42, left=90, right=90)
            p = c.paragraphs[0]
            p.alignment = al
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(hdr_t)
            r.font.name, r.font.size, r.font.bold, r.font.color.rgb = "Times New Roman", Pt(9.8), True, RGBColor(0xFF, 0xFF, 0xFF)

        for idx, (k, text, major) in enumerate(entries):
            row = tbl.rows[idx + 1]
            row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            c0, c1 = row.cells[0], row.cells[1]
            c0.width, c1.width = Inches(5.52), Inches(0.95)
            bg = "F3F4F6" if major else "FFFFFF"
            set_cell_shading(c0, bg)
            set_cell_shading(c1, bg)
            set_cell_margins(c0, top=22, bottom=22, left=(90 if major else 210), right=80)
            set_cell_margins(c1, top=22, bottom=22, left=55, right=90)

            for c, val, al in [(c0, text, WD_ALIGN_PARAGRAPH.LEFT), (c1, str(page_map.get(k, "--")), WD_ALIGN_PARAGRAPH.RIGHT)]:
                p = c.paragraphs[0]
                p.alignment = al
                p.paragraph_format.space_after = Pt(0)
                r = p.add_run(val)
                r.font.name = "Times New Roman"
                r.font.size = Pt(9.8 if major else 9.3)
                r.font.bold = major

    docx_index_table("TABLE OF CONTENTS", TOC_ENTRIES, "Section / Chapter", space_before=0)
    doc.add_page_break()
    docx_index_table("LIST OF FIGURES", FIGURE_ENTRIES, "Figure Caption", space_before=0)
    docx_index_table("LIST OF TABLES", TABLE_ENTRIES, "Table Caption", space_before=12)
    doc.add_page_break()

    # Render Chapters (natural page flow, zero blank spacer paragraphs)
    blocks = get_content_blocks()
    for b_idx, block in enumerate(blocks):
        kind = block[0]
        if kind == "h1":
            _, text, pb = block
            if pb:
                doc.add_page_break()
            p = doc.add_heading(text, level=1)
            if b_idx == 0:
                p.paragraph_format.space_before = Pt(0)
            add_bottom_border(p, color="1B365D", sz="6")
        elif kind == "h2":
            p = doc.add_heading(block[1], level=2)
            # Tighter top spacing if immediately after H1
            if b_idx > 0 and blocks[b_idx - 1][0] == "h1":
                p.paragraph_format.space_before = Pt(4)
        elif kind == "p":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(5)
            p.paragraph_format.widow_control = True
            if block[1].rstrip().endswith(":"):
                p.paragraph_format.keep_with_next = True
            r = p.add_run(block[1])
            r.font.name, r.font.size = "Times New Roman", Pt(11.0)
        elif kind == "bullets":
            for b_pos, item in enumerate(block[1]):
                p = doc.add_paragraph(style="List Bullet")
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.line_spacing = 1.15
                p.paragraph_format.space_after = Pt(5 if b_pos == len(block[1]) - 1 else 2.5)
                p.paragraph_format.widow_control = True
                if ":" in item and item.index(":") < 50:
                    lead, rest = item.split(":", 1)
                    r1 = p.add_run(lead + ":")
                    r1.font.name, r1.font.size, r1.font.bold = "Times New Roman", Pt(11.0), True
                    r2 = p.add_run(rest)
                    r2.font.name, r2.font.size = "Times New Roman", Pt(11.0)
                else:
                    r = p.add_run(item)
                    r.font.name, r.font.size = "Times New Roman", Pt(11.0)
        elif kind == "table":
            _, headers, rows, widths, caption = block
            pc = doc.add_paragraph()
            pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pc.paragraph_format.space_before = Pt(6)
            pc.paragraph_format.space_after = Pt(3)
            pc.paragraph_format.keep_with_next = True
            rc = pc.add_run(caption)
            rc.font.name, rc.font.size, rc.font.bold, rc.font.color.rgb = "Times New Roman", Pt(10.0), True, DOCX_NAVY

            tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            set_table_borders(tbl, color="6B7280", sz="4")
            tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
            keep_whole_tbl = len(rows) <= 8
            for j, ht in enumerate(headers):
                c = tbl.rows[0].cells[j]
                c.width = Inches(widths[j])
                set_cell_shading(c, "1B365D")
                set_cell_margins(c, top=48, bottom=48, left=85, right=85)
                p = c.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after = Pt(0)
                if keep_whole_tbl:
                    p.paragraph_format.keep_with_next = True
                r = p.add_run(ht)
                r.font.name, r.font.size, r.font.bold, r.font.color.rgb = "Times New Roman", Pt(9.8), True, RGBColor(0xFF, 0xFF, 0xFF)

            for i, rv in enumerate(rows):
                row = tbl.rows[i + 1]
                row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
                bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
                for j, val in enumerate(rv):
                    c = row.cells[j]
                    c.width = Inches(widths[j])
                    c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                    set_cell_shading(c, bg)
                    set_cell_margins(c, top=42, bottom=42, left=85, right=85)
                    p = c.paragraphs[0]
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.space_after = Pt(0)
                    p.paragraph_format.line_spacing = 1.12
                    if keep_whole_tbl and i < len(rows) - 1:
                        p.paragraph_format.keep_with_next = True
                    r = p.add_run(str(val))
                    r.font.name, r.font.size, r.font.bold = "Times New Roman", Pt(9.5), (j == 0)
        elif kind == "diagram":
            _, fname, caption, w_in = block
            pi = doc.add_paragraph()
            pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pi.paragraph_format.space_before = Pt(4)
            pi.paragraph_format.space_after = Pt(2)
            pi.paragraph_format.keep_with_next = True
            pi.add_run().add_picture(os.path.join(BASE_DIR, fname), width=Inches(w_in))

            pc = doc.add_paragraph()
            pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pc.paragraph_format.space_after = Pt(5)
            rc = pc.add_run(caption)
            rc.font.name, rc.font.size, rc.font.bold, rc.font.italic, rc.font.color.rgb = (
                "Times New Roman", Pt(10.0), True, True, DOCX_NAVY
            )
        elif kind == "refs":
            for ref in block[1]:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.15
                p.paragraph_format.space_after = Pt(2.0)
                p.paragraph_format.left_indent = Inches(0.28)
                p.paragraph_format.first_line_indent = Inches(-0.28)
                p.paragraph_format.widow_control = True
                r = p.add_run(ref)
                r.font.name, r.font.size = "Times New Roman", Pt(10.0)

    doc.save(DOCX_OUT)
    print("Built DOCX:", DOCX_OUT)


# ==============================================================================
# RENDERER B: REPORTLAB A4 PUBLICATION PDF (2-PASS SYNCHRONIZED TOC & X of Y)
# ==============================================================================
class SynopsisCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(total_pages)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages):
        page_num = self._pageNumber
        if page_num == 1:
            return  # Cover page has no running header/footer
        w, h = A4
        left_x = 0.95 * inch
        right_x = w - 0.85 * inch

        # Header
        self.saveState()
        self.setFont("Times-Italic", 9.5)
        self.setFillColor(RL_MUTED)
        self.drawRightString(right_x, h - 0.50 * inch, "StayEase \u2014 MCA Project Synopsis (25VC352)")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(left_x, h - 0.58 * inch, right_x, h - 0.58 * inch)

        # Footer
        self.line(left_x, 0.58 * inch, right_x, 0.58 * inch)
        self.setFont("Times-Roman", 9.0)
        self.drawString(left_x, 0.42 * inch, "StayEase: A Web-Based Property Rental and Booking Platform")
        self.drawRightString(right_x, 0.42 * inch, f"Page {page_num} of {total_pages}")
        self.restoreState()


class TrackingDocTemplate(BaseDocTemplate):
    def __init__(self, filename, page_tracker, **kwargs):
        super().__init__(filename, **kwargs)
        self.page_tracker = page_tracker

    def _register_keys(self, obj):
        key = getattr(obj, "_toc_key", None)
        if key:
            self.page_tracker[key] = self.page
        content = getattr(obj, "_content", None)
        if content:
            for child in content:
                self._register_keys(child)

    def afterFlowable(self, flowable):
        self._register_keys(flowable)


class KeepTable(Table):
    """Single-row chapter heading table that obeys ReportLab's keepWithNext chaining."""
    keepWithNext = True

    def getKeepWithNext(self):
        return bool(self.__dict__.get("keepWithNext", True))


def build_pdf_pass(page_map=None):
    page_map = page_map or {}
    tracked_pages = {}
    w, h = A4
    content_w = w - 1.80 * inch  # 6.47 in
    frame = Frame(
        0.95 * inch, 0.78 * inch,
        content_w, h - 1.56 * inch,
        id="main_frame", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0
    )

    doc = TrackingDocTemplate(PDF_OUT, tracked_pages, pagesize=A4)
    doc.addPageTemplates([PageTemplate(id="Normal", frames=[frame])])

    # Academic Paragraph Styles
    s_cov_college = ParagraphStyle("CovCollege", fontName="Times-Bold", fontSize=17, leading=21, alignment=TA_CENTER, textColor=RL_NAVY, spaceAfter=6)
    s_cov_loc = ParagraphStyle("CovLoc", fontName="Times-Bold", fontSize=12, leading=15, alignment=TA_CENTER, textColor=RL_BLACK, spaceAfter=3)
    s_cov_aff = ParagraphStyle("CovAff", fontName="Times-Italic", fontSize=11, leading=14, alignment=TA_CENTER, textColor=RL_MUTED, spaceAfter=12)
    s_cov_syn = ParagraphStyle("CovSyn", fontName="Times-Bold", fontSize=15, leading=19, alignment=TA_CENTER, textColor=RL_NAVY, spaceAfter=10)
    s_cov_app = ParagraphStyle("CovApp", fontName="Times-Bold", fontSize=22, leading=26, alignment=TA_CENTER, textColor=RL_BLACK, spaceBefore=6, spaceAfter=4)
    s_cov_title = ParagraphStyle("CovTitle", fontName="Times-Bold", fontSize=14, leading=18, alignment=TA_CENTER, textColor=RL_NAVY, spaceAfter=10)
    s_cov_fulf = ParagraphStyle("CovFulf", fontName="Times-Italic", fontSize=11.5, leading=15, alignment=TA_CENTER, textColor=RL_BLACK, spaceAfter=6)
    s_cov_dept = ParagraphStyle("CovDept", fontName="Times-Bold", fontSize=12.5, leading=16, alignment=TA_CENTER, textColor=RL_BLACK, spaceAfter=12)
    s_cov_sub = ParagraphStyle("CovSub", fontName="Times-Bold", fontSize=12, leading=15, alignment=TA_CENTER, textColor=RL_NAVY, spaceAfter=6, spaceBefore=8)
    s_cov_guide_name = ParagraphStyle("CovGuideName", fontName="Times-Bold", fontSize=12.5, leading=16, alignment=TA_CENTER, textColor=RL_BLACK, spaceAfter=2)
    s_cov_guide_role = ParagraphStyle("CovGuideRole", fontName="Times-Italic", fontSize=11, leading=14, alignment=TA_CENTER, textColor=RL_BLACK, spaceAfter=12)

    s_h1 = ParagraphStyle("H1", fontName="Times-Bold", fontSize=15.0, leading=18.5, textColor=RL_NAVY, spaceBefore=0, spaceAfter=0, keepWithNext=True)
    s_h2 = ParagraphStyle("H2", fontName="Times-Bold", fontSize=12.5, leading=15.8, textColor=RL_BLACK, spaceBefore=7, spaceAfter=2.5, keepWithNext=True)
    s_h2_tight = ParagraphStyle("H2Tight", parent=s_h2, spaceBefore=3)
    s_body = ParagraphStyle("Body", fontName="Times-Roman", fontSize=11.0, leading=13.4, alignment=TA_JUSTIFY, textColor=RL_BLACK, spaceAfter=5.0, allowWidows=0, allowOrphans=0)
    s_body_keep = ParagraphStyle("BodyKeep", parent=s_body, keepWithNext=True)
    s_bullet = ParagraphStyle("Bullet", fontName="Times-Roman", fontSize=11.0, leading=13.4, alignment=TA_JUSTIFY, leftIndent=16, firstLineIndent=-9, textColor=RL_BLACK, spaceAfter=2.5, allowWidows=0, allowOrphans=0)
    s_bullet_last = ParagraphStyle("BulletLast", parent=s_bullet, spaceAfter=5.0)
    s_tbl_cap = ParagraphStyle("TblCap", fontName="Times-Bold", fontSize=10.0, leading=13.0, alignment=TA_CENTER, textColor=RL_NAVY, spaceBefore=6, spaceAfter=3, keepWithNext=True)
    s_fig_cap = ParagraphStyle("FigCap", fontName="Times-BoldItalic", fontSize=10.0, leading=13.0, alignment=TA_CENTER, textColor=RL_NAVY, spaceBefore=2, spaceAfter=5)
    s_idx_hdr = ParagraphStyle("IdxHdr", fontName="Times-Bold", fontSize=14.5, leading=18, alignment=TA_CENTER, textColor=RL_NAVY, spaceBefore=0, spaceAfter=6, keepWithNext=True)
    s_idx_hdr_spaced = ParagraphStyle("IdxHdrSpaced", parent=s_idx_hdr, spaceBefore=12)
    s_ref = ParagraphStyle("Ref", fontName="Times-Roman", fontSize=10.0, leading=12.2, alignment=TA_LEFT, leftIndent=20, firstLineIndent=-20, textColor=RL_BLACK, spaceAfter=2.0, allowWidows=0, allowOrphans=0)

    s_th = ParagraphStyle("TH", fontName="Times-Bold", fontSize=9.8, leading=12.2, textColor=colors.white)
    s_td_bold = ParagraphStyle("TDB", fontName="Times-Bold", fontSize=9.5, leading=11.8, textColor=RL_BLACK)
    s_td = ParagraphStyle("TD", fontName="Times-Roman", fontSize=9.5, leading=11.8, textColor=RL_BLACK)
    s_toc_maj = ParagraphStyle("TOCM", fontName="Times-Bold", fontSize=9.8, leading=12.0, textColor=RL_BLACK)
    s_toc_min = ParagraphStyle("TOCS", fontName="Times-Roman", fontSize=9.3, leading=11.4, leftIndent=12, textColor=RL_BLACK)
    s_toc_pg_m = ParagraphStyle("TOCPGM", fontName="Times-Bold", fontSize=9.8, leading=12.0, alignment=TA_RIGHT, textColor=RL_BLACK)
    s_toc_pg_s = ParagraphStyle("TOCPGS", fontName="Times-Roman", fontSize=9.3, leading=11.4, alignment=TA_RIGHT, textColor=RL_BLACK)

    story = []

    # 1. Cover Page
    story.append(Paragraph("ABES ENGINEERING COLLEGE", s_cov_college))
    if os.path.exists(LOGO_PATH):
        with PILImage.open(LOGO_PATH) as im:
            iw, ih = im.size
        logo_w = 1.1 * inch
        logo_img = RLImage(LOGO_PATH, width=logo_w, height=logo_w * (ih / iw))
        logo_img.hAlign = "CENTER"
        story.append(logo_img)
        story.append(Spacer(1, 5))

    story.append(Paragraph("Ghaziabad, Uttar Pradesh", s_cov_loc))
    story.append(Paragraph("Affiliated to Dr. A.P.J. Abdul Kalam Technical University (AKTU), Uttar Pradesh", s_cov_aff))
    syn_tbl = Table([[Paragraph("PROJECT SYNOPSIS", s_cov_syn)]], colWidths=[4.2 * inch])
    syn_tbl.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("LINEBELOW", (0, 0), (-1, -1), 1.2, RL_NAVY),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(syn_tbl)
    story.append(Paragraph("StayEase", s_cov_app))
    story.append(Paragraph("A Web-Based Property Rental and Booking Platform", s_cov_title))
    story.append(Paragraph(
        "Submitted in partial fulfilment of the requirements for the degree of<br/>Master of Computer Applications",
        s_cov_fulf
    ))
    story.append(Paragraph("Department of Computer Applications", s_cov_dept))
    story.append(Paragraph("Submitted by:", s_cov_sub))

    stu_data = [
        [Paragraph(xml_escape(k), s_td_bold), Paragraph(xml_escape(v), s_td)]
        for k, v in STUDENT_ROWS
    ]
    stu_tbl = Table(stu_data, colWidths=[2.2 * inch, 3.2 * inch])
    stu_tbl.hAlign = "CENTER"
    stu_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), RL_MAJOR_ROW),
        ("GRID", (0, 0), (-1, -1), 0.6, RL_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(stu_tbl)
    story.append(Spacer(1, 8))
    story.append(Paragraph("Under the Guidance of:", s_cov_sub))
    story.append(Paragraph("Mr. Chirag Jain", s_cov_guide_name))
    story.append(Paragraph("Faculty Member, Department of Computer Applications", s_cov_guide_role))
    story.append(Paragraph("Academic Session: 2026\u20132027", ParagraphStyle(
        "CovSess", fontName="Times-Bold", fontSize=12, alignment=TA_CENTER, textColor=RL_NAVY
    )))
    story.append(PageBreak())

    # 2. Index tables helper
    def pdf_index_table(title, entries, col_title, track_key=None, spaced=False):
        p_hdr = Paragraph(xml_escape(title), s_idx_hdr_spaced if spaced else s_idx_hdr)
        if track_key:
            p_hdr._toc_key = track_key
        story.append(p_hdr)

        rows_data = [[Paragraph(xml_escape(col_title), s_th), Paragraph("Page No.", ParagraphStyle("THR", parent=s_th, alignment=TA_RIGHT))]]
        style_cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), RL_NAVY),
            ("GRID", (0, 0), (-1, -1), 0.5, RL_LIGHT_BORDER),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]
        for idx, (k, label, major) in enumerate(entries, start=1):
            pg = str(page_map.get(k, "--"))
            rows_data.append([
                Paragraph(xml_escape(label), s_toc_maj if major else s_toc_min),
                Paragraph(pg, s_toc_pg_m if major else s_toc_pg_s),
            ])
            if major:
                style_cmds.append(("BACKGROUND", (0, idx), (-1, idx), RL_MAJOR_ROW))

        tbl = Table(rows_data, colWidths=[5.52 * inch, 0.95 * inch], repeatRows=1)
        tbl.setStyle(TableStyle(style_cmds))
        story.append(tbl)

    pdf_index_table("TABLE OF CONTENTS", TOC_ENTRIES, "Section / Chapter")
    story.append(PageBreak())
    pdf_index_table("LIST OF FIGURES", FIGURE_ENTRIES, "Figure Caption", track_key="LIST OF FIGURES", spaced=False)
    pdf_index_table("LIST OF TABLES", TABLE_ENTRIES, "Table Caption", track_key="LIST OF TABLES", spaced=True)
    story.append(PageBreak())

    # Flowable constructors for structured keep-together chains
    def make_h1(text):
        p = Paragraph(xml_escape(text), s_h1)
        p._toc_key = text.split(":", 1)[0] + ":"
        htbl = KeepTable([[p]], colWidths=[content_w])
        htbl.setStyle(TableStyle([
            ("LINEBELOW", (0, 0), (-1, -1), 1.0, RL_NAVY),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        htbl._toc_key = p._toc_key
        return htbl

    def make_h2(text, tight=False):
        p = Paragraph(xml_escape(text), s_h2_tight if tight else s_h2)
        p._toc_key = text.split(" ", 1)[0] + " "
        return p

    def make_p(text, force_keep=False):
        keep = force_keep or text.rstrip().endswith(":")
        return Paragraph(xml_escape(text), s_body_keep if keep else s_body)

    def make_bullets(items):
        out = []
        last_idx = len(items) - 1
        for pos, item in enumerate(items):
            if ":" in item and item.index(":") < 50:
                lead, rest = item.split(":", 1)
                html = f"\u2022 <b>{xml_escape(lead)}:</b>{xml_escape(rest)}"
            else:
                html = f"\u2022 {xml_escape(item)}"
            out.append(Paragraph(html, s_bullet_last if pos == last_idx else s_bullet))
        return out

    def make_table(block):
        _, headers, rows, widths, caption = block
        cap_key = caption.split(":", 1)[0] + ":"
        pc = Paragraph(xml_escape(caption), s_tbl_cap)
        pc._toc_key = cap_key

        t_rows = [[Paragraph(xml_escape(ht), s_th) for ht in headers]]
        for rv in rows:
            t_rows.append([
                Paragraph(xml_escape(str(val)).replace("\n", "<br/>"), s_td_bold if j == 0 else s_td)
                for j, val in enumerate(rv)
            ])
        tbl = Table(t_rows, colWidths=[w_col * inch for w_col in widths], repeatRows=1)
        cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), RL_NAVY),
            ("GRID", (0, 0), (-1, -1), 0.5, RL_BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]
        for idx in range(1, len(t_rows)):
            if idx % 2 == 0:
                cmds.append(("BACKGROUND", (0, idx), (-1, idx), RL_ALT_ROW))
        tbl.setStyle(TableStyle(cmds))
        return pc, tbl, len(rows)

    def make_diagram(block):
        _, fname, caption, w_in = block
        img_path = os.path.join(BASE_DIR, fname)
        with PILImage.open(img_path) as im:
            iw, ih = im.size
        img_w = w_in * inch
        img_h = img_w * (ih / iw)
        rl_img = RLImage(img_path, width=img_w, height=img_h)
        rl_img.hAlign = "CENTER"
        pc = Paragraph(xml_escape(caption), s_fig_cap)
        pc._toc_key = caption.split(":", 1)[0] + ":"
        return KeepTogether([Spacer(1, 3), rl_img, pc])

    # 3. Chapters (natural flow + anti-stranding KeepTogether grouping)
    blocks = get_content_blocks()
    i = 0
    while i < len(blocks):
        block = blocks[i]
        kind = block[0]
        if kind == "h1":
            _, text, pb = block
            if pb:
                story.append(PageBreak())
            elif i > 0:
                story.append(Spacer(1, 10))
            htbl = make_h1(text)
            if i + 1 < len(blocks) and blocks[i + 1][0] == "h2":
                h2_p = make_h2(blocks[i + 1][1], tight=True)
                if i + 2 < len(blocks) and blocks[i + 2][0] == "p" and blocks[i + 2][1].rstrip().endswith(":") and i + 3 < len(blocks) and blocks[i + 3][0] == "bullets":
                    p_lead = make_p(blocks[i + 2][1], force_keep=True)
                    blts = make_bullets(blocks[i + 3][1])
                    story.append(KeepTogether([htbl, h2_p, p_lead, blts[0]]))
                    story.extend(blts[1:])
                    i += 4
                elif i + 2 < len(blocks) and blocks[i + 2][0] == "p":
                    story.append(KeepTogether([htbl, h2_p, make_p(blocks[i + 2][1])]))
                    i += 3
                elif i + 2 < len(blocks) and blocks[i + 2][0] == "bullets":
                    blts = make_bullets(blocks[i + 2][1])
                    story.append(KeepTogether([htbl, h2_p, blts[0]]))
                    story.extend(blts[1:])
                    i += 3
                else:
                    story.append(KeepTogether([htbl, h2_p]))
                    i += 2
            else:
                story.append(htbl)
                i += 1
        elif kind == "h2":
            h2_p = make_h2(block[1], tight=False)
            if i + 1 < len(blocks) and blocks[i + 1][0] == "table" and len(blocks[i + 1][2]) <= 8:
                pc, tbl, _ = make_table(blocks[i + 1])
                story.append(KeepTogether([h2_p, pc, tbl, Spacer(1, 4)]))
                i += 2
            elif i + 1 < len(blocks) and blocks[i + 1][0] == "p" and blocks[i + 1][1].rstrip().endswith(":") and i + 2 < len(blocks) and blocks[i + 2][0] == "bullets":
                p_lead = make_p(blocks[i + 1][1], force_keep=True)
                blts = make_bullets(blocks[i + 2][1])
                story.append(KeepTogether([h2_p, p_lead, blts[0]]))
                story.extend(blts[1:])
                i += 3
            elif i + 1 < len(blocks) and blocks[i + 1][0] == "bullets":
                blts = make_bullets(blocks[i + 1][1])
                story.append(KeepTogether([h2_p, blts[0]]))
                story.extend(blts[1:])
                i += 2
            elif i + 1 < len(blocks) and blocks[i + 1][0] == "p":
                story.append(KeepTogether([h2_p, make_p(blocks[i + 1][1])]))
                i += 2
            else:
                story.append(h2_p)
                i += 1
        elif kind == "p":
            if block[1].rstrip().endswith(":") and i + 1 < len(blocks) and blocks[i + 1][0] == "bullets":
                blts = make_bullets(blocks[i + 1][1])
                story.append(KeepTogether([make_p(block[1], force_keep=True), blts[0]]))
                story.extend(blts[1:])
                i += 2
            else:
                story.append(make_p(block[1]))
                i += 1
        elif kind == "bullets":
            story.extend(make_bullets(block[1]))
            i += 1
        elif kind == "table":
            pc, tbl, nrows = make_table(block)
            if nrows <= 8:
                story.append(KeepTogether([pc, tbl, Spacer(1, 4)]))
            else:
                story.append(KeepTogether([pc, tbl, Spacer(1, 4)]))
            i += 1
        elif kind == "diagram":
            story.append(make_diagram(block))
            i += 1
        elif kind == "refs":
            for ref in block[1]:
                story.append(Paragraph(xml_escape(ref), s_ref))
            i += 1

    doc.build(story, canvasmaker=SynopsisCanvas)
    return tracked_pages


def main():
    # Pass 1: measure true PDF page numbers across all chapters, subsections, figures, tables
    pass1_pages = build_pdf_pass(page_map={})
    # Pass 2: rebuild PDF with true page numbers, verify stability (one stabilization pass if needed)
    pass2_pages = build_pdf_pass(page_map=pass1_pages)
    if pass2_pages != pass1_pages:
        pass2_pages = build_pdf_pass(page_map=pass2_pages)

    expected_keys = (
        ["LIST OF FIGURES", "LIST OF TABLES"]
        + [k for k, _, _ in TOC_ENTRIES if k not in ("LIST OF FIGURES", "LIST OF TABLES")]
        + [k for k, _, _ in FIGURE_ENTRIES]
        + [k for k, _, _ in TABLE_ENTRIES]
    )
    missing = [k for k in expected_keys if k not in pass2_pages]
    if missing:
        raise RuntimeError(f"Missing tracked TOC/Index keys: {missing}")

    # Render identical DOCX using verified page_map
    render_docx(pass2_pages)

    print("Synchronized TOC Page Map sample:", json.dumps({
        k: pass2_pages[k] for k in sorted(pass2_pages.keys())[:10]
    }))
    print("Built PDF :", PDF_OUT)
    print("Total entries tracked:", len(pass2_pages))


if __name__ == "__main__":
    main()
