# StayEase — Complete Project Reverse Engineering & Deep Learning Guide

> **An Exhaustive, Evidence-Based Architecture, Codebase Investigation, and Interview Preparation Manual**  
> *Author / Investigator: Senior Software Engineer & Debugging Mentor*  
> *Target Repository: StayEase (Full-Stack Property Rental & Booking Platform)*  
> *Verified Root Directory: `d:\Web_Development\Major_Project (2)\Major_Project`*  
> *Generated Date: October 2026*

---

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Technologies and Dependencies](#2-technologies-and-dependencies)
3. [Architecture Diagrams](#3-architecture-diagrams)
4. [Complete Folder and File Guide](#4-complete-folder-and-file-guide)
5. [Application Startup and Configuration](#5-application-startup-and-configuration)
6. [Frontend Execution Flow](#6-frontend-execution-flow)
7. [Backend Execution Flow](#7-backend-execution-flow)
8. [Feature Inventory](#8-feature-inventory)
9. [Detailed End-to-End Explanation of Every Important Feature](#9-detailed-end-to-end-explanation-of-every-important-feature)
10. [Important Functions and Their Callers](#10-important-functions-and-their-callers)
11. [Database and Data Flow](#11-database-and-data-flow)
12. [Authentication and Security](#12-authentication-and-security)
13. [APIs and External Integrations](#13-apis-and-external-integrations)
14. [Error Handling and Debugging](#14-error-handling-and-debugging)
15. [How to Run, Test, Build, and Deploy](#15-how-to-run-test-build-and-deploy)
16. [How to Modify Existing Features](#16-how-to-modify-existing-features)
17. [How to Implement a New Feature](#17-how-to-implement-a-new-feature)
18. [Technical Concepts Explained Through Project Examples](#18-technical-concepts-explained-through-project-examples)
19. [Technical Review and Recommended Improvements](#19-technical-review-and-recommended-improvements)
20. [Common Interview Questions with Grounded Answers](#20-common-interview-questions-with-grounded-answers)
21. [Practical Exercises and Debugging Challenges](#21-practical-exercises-and-debugging-challenges)
22. [Glossary of Technical Terms](#22-glossary-of-technical-terms)
23. [Topics That Remain Unverified or Need Further Investigation](#23-topics-that-remain-unverified-or-need-further-investigation)

---

## 1. Project Overview

### What is StayEase?
**StayEase** is a production-grade, full-stack vacation rental and property listing web application modeled after modern travel platforms like Airbnb. It allows property owners ("Hosts") to publish listings with multi-category photo galleries, geolocated coordinates, prices, and room specifications. Concurrently, it empowers travelers ("Guests") to discover accommodations using structured database filters, dynamic interactive maps, or natural language AI search. Guests can book stays via an integrated payment gateway (Razorpay), review stays, and manage reservations with automatic cancellation fee policies.

### Core Value Proposition & Real-World Utility
1. **Property Exploration & Discovery**: Users can browse verified stays across categories (houses, apartments, beachfront, cabins, etc.), apply combined multi-attribute filters (city location, price slider, BHK layout, furnishing status, sorting), or query an AI search engine using conversational phrases (e.g., *"2 BHK flat in Noida under ₹18,000 with balcony"*).
2. **Interactive Visual Mapping**: Every property listing is geocoded using the Mapbox Geocoding SDK. Geocoordinates are stored in MongoDB as GeoJSON `Point` primitives and visualized on client-side WebGL maps.
3. **End-to-End Secure Booking Lifecycle**: Guests select check-in and check-out dates, review an automated pricing breakdown (subtotal + 18% GST), and initiate transactions through Razorpay. Server-side signature verification prevents client tampering, with an automated 1-hour free cancellation and refund policy.
4. **AI-Assisted Experience (Dual Provider: Groq / Google Gemini)**:
   - **Host Listing Assistant**: Hosts provide raw bullet points or rough notes, and the AI extracts structured titles, descriptions, categories, and bedroom counts.
   - **Property Grounded Q&A**: Guests can chat with an AI assistant on any property page; answers are strictly constrained to factual listing data to eliminate hallucinations.
   - **AI Review Enhancer & Sentiment Summarizer**: Polishes rough guest notes into well-crafted feedback and aggregates multi-review sentiment into concise summaries.
   - **Personalized Smart Recommendations & Side-by-Side Comparison**: Algorithmic scoring matches user preferences with an AI narrative explaining why a stay was recommended.

---

## 2. Technologies and Dependencies

The application is built on the **MEN / MVC stack** (MongoDB, Express.js, Node.js, with server-side rendered EJS templates).

### Technology Stack Summary Table

| Category | Technology / Library | Version | Role in Project |
| :--- | :--- | :--- | :--- |
| **Runtime Environment** | Node.js | `>=20.x` (target `v22.4.1`) | Server-side JavaScript runtime |
| **Web Framework** | Express.js | `^4.19.2` | HTTP request routing, middleware pipeline, REST endpoints |
| **Database & ODM** | MongoDB & Mongoose | `^8.5.1` | NoSQL document database, object modeling, schema validation |
| **Session Store** | `connect-mongo` | `^5.1.0` | Persists user sessions in MongoDB rather than volatile RAM |
| **Session Management** | `express-session` | `^1.18.0` | Signed HTTP cookies, server-side session state |
| **View Template Engine** | EJS & `ejs-mate` | `ejs ^3.1.10`, `ejs-mate ^4.0.0` | Server-rendered HTML with layouts, partials, and variable blocks |
| **Authentication Engine**| Passport.js | `^0.7.0` | Pluggable authentication middleware |
| **Local Auth Strategy** | `passport-local` & `passport-local-mongoose` | `^1.0.0`, `^8.0.0` | Salted SHA-512 password hashing, username/password auth |
| **OAuth 2.0 Strategy** | `passport-google-oauth20` | `^2.0.0` | One-click Google Sign-In with automated user provisioning |
| **Schema Validation** | Joi | `^17.13.3` | Object schema validation for HTTP request bodies |
| **File Upload Handling** | Multer | `^1.4.5-lts.1` | `multipart/form-data` parsing for single and multi-photo uploads |
| **Cloud Storage** | Cloudinary & `multer-storage-cloudinary` | `cloudinary ^2.3.0`, `storage ^4.0.0` | Cloud media hosting, CDN transformation, image resizing |
| **Maps & Geocoding** | Mapbox GL JS & `@mapbox/mapbox-sdk` | SDK `^0.16.0`, Client `v3.5.1` | Forward geocoding of city/addresses to longitude/latitude; WebGL maps |
| **Payment Gateway** | Razorpay Node SDK | `^2.9.6` | Order creation, payment verification via HMAC-SHA256 signatures |
| **Email Transporter** | Nodemailer | `^7.0.3` | SMTP transmission for verification tokens and password resets |
| **AI LLM Client** | Axios | `^1.7.4` | HTTP client communicating with Groq Cloud (Llama 3.3) or Gemini API |
| **Flash Notifications** | `connect-flash` | `^0.1.1` | Session-backed single-render alert messages |
| **HTTP Method Override** | `method-override` | `^3.0.0` | Enables `PUT` and `DELETE` requests from standard HTML forms |
| **Date Manipulation** | Moment.js | `^2.30.1` | Date calculations and formatted booking calendars |
| **Environment Config** | Dotenv | `^16.4.5` | Injects `.env` key-value pairs into `process.env` in development |
| **Frontend Styling** | Bootstrap 5.3.3 & FontAwesome 6.5.2 | CDN | Responsive grid, glassmorphic UI, modals, icons |

---

## 3. Architecture Diagrams

### 3.1 High-Level System Architecture

```mermaid
flowchart TD
    UserClient["Client Web Browser (Desktop / Mobile)"]
    
    subgraph ReverseProxy["Edge / Hosting Layer"]
        Render["Reverse Proxy / SSL Termination"]
    end
    
    subgraph ApplicationServer["Express.js Server (Port 8080)"]
        MW["Middleware Pipeline (Sessions, Flash, Passport, Parsers)"]
        Router["Express Routers (/listings, /reservations, /api/ai, etc.)"]
        Controller["MVC Controllers (listings.js, reservations.js, etc.)"]
        Service["Services (aiService.js)"]
    end
    
    subgraph DataLayer["Storage & Database"]
        Atlas["MongoDB Atlas Cluster (Listings, Users, Reviews, Reservations, Sessions)"]
    end
    
    subgraph ExternalAPIs["Third-Party Cloud APIs"]
        Mapbox["Mapbox Geocoding & Vector Tiles"]
        Cloudinary["Cloudinary Media Storage"]
        Razorpay["Razorpay Payment Gateway"]
        GoogleOAuth["Google Identity Services (OAuth 2.0)"]
        EmailService["Google Gmail SMTP (Nodemailer)"]
        LLMProvider["Groq (Llama 3.3) / Google Gemini API"]
    end
    
    UserClient <-->|HTTPS Requests / HTML & JSON Responses| Render
    Render <--> ApplicationServer
    MW --> Router --> Controller
    Controller --> Service
    Controller <-->|Mongoose Queries| Atlas
    Controller <-->|Forward Geocoding| Mapbox
    Controller <-->|Upload Media| Cloudinary
    Controller <-->|Create Orders / Verify Signatures| Razorpay
    MW <-->|OAuth Profile Exchange| GoogleOAuth
    Controller <-->|Send Token Emails| EmailService
    Service <-->|Prompt Completion & JSON Mode| LLMProvider
```

### 3.2 Request-Response Lifecycle Flowchart

```mermaid
sequenceDiagram
    autonumber
    actor Guest as Browser / Guest
    participant App as Express (app.js)
    participant Auth as Middleware (isLoggedIn / isOwner)
    participant Ctrl as Listing Controller
    participant DB as MongoDB Atlas
    participant View as EJS Engine (ejs-mate)

    Guest->>App: GET /listings?location=Noida&bedrooms=2&sort=price_asc
    App->>App: Session lookup (MongoStore) & Flash locals
    App->>Ctrl: invoke index(req, res)
    Ctrl->>Ctrl: Build MongoDB dynamic query object ($and, regex, $gte/$lte)
    Ctrl->>DB: Listing.find(filterQuery).sort({ price: 1 })
    DB-->>Ctrl: Array of matching listing documents
    Ctrl->>View: res.render("listings/index.ejs", { allListings, reqQuery })
    View->>View: Inject boilerplate.ejs, navbar.ejs, footer.ejs
    View-->>App: Compiled complete HTML string
    App-->>Guest: 200 OK (Rendered HTML Page with Stays)
```

### 3.3 Entity-Relationship (ER) Data Model Diagram

```mermaid
erDiagram
    USER ||--o{ LISTING : "owns (as host)"
    USER ||--o{ REVIEW : "writes (as author)"
    USER ||--o{ RESERVATION : "books (as guest)"
    LISTING ||--o{ REVIEW : "contains"
    LISTING ||--o{ RESERVATION : "allotted for"

    USER {
        ObjectId _id PK
        string email UK
        string username
        string googleId UK "sparse"
        boolean isVerified
        string verificationToken
        date verificationTokenExpires
        string resetPasswordToken
        date resetPasswordExpires
        string hash "Passport Salted Hash"
        string salt "Passport Salt"
        object preferences
    }

    LISTING {
        ObjectId _id PK
        string title
        string description
        number price
        string location
        string country
        number category "1=Trending, 2=House, 3=Flat, etc."
        number bedrooms
        string furnishing
        string[] amenities
        string[] highlights
        object geometry "GeoJSON Point [lng, lat]"
        object image "url, filename"
        object[] images "Categorized room photos"
        ObjectId owner FK "ref User"
        ObjectId[] reviews FK "ref Review"
    }

    REVIEW {
        ObjectId _id PK
        string comment
        number rating "1 to 5"
        date createdAt
        ObjectId author FK "ref User"
    }

    RESERVATION {
        ObjectId _id PK
        ObjectId listing FK "ref Listing"
        ObjectId user FK "ref User"
        date checkIn
        date checkOut
        number numberOfGuests
        number totalPrice
        string status "pending | confirmed | failed | cancelled"
        string orderId "Razorpay order_id"
        string paymentId "Razorpay payment_id"
        date cancelledAt
        number refundAmount
        number cancellationFee
        string cancellationReason
        string refundStatus
        date createdAt
    }
```

---

## 4. Complete Folder and File Guide

```
d:\Web_Development\Major_Project (2)\Major_Project
│
├── app.js                         # Application entry point: Express setup, database connection, middleware, routes
├── cloudConfig.js                 # Cloudinary SDK credentials and Multer Storage engine config
├── middleware.js                  # Authentication, authorization, ownership, and Joi validation middleware
├── schema.js                      # Joi validation schemas for listings and reviews
├── package.json                   # Dependency definitions, engine requirements, project metadata
├── package-lock.json              # Exact tree of resolved transitive npm dependencies
├── .env                           # Environment variables (DB URL, API secrets, OAuth tokens) - NEVER COMMITTED
├── .gitignore                     # Git exclusion rules for node_modules, .env, and logs
├── README.md                      # High-level repository documentation
│
├── controllers/                   # Business logic layer (MVC Controllers)
│   ├── ai.js                      # Endpoints for AI search parsing, auto-fill, chat, and review enhancement
│   ├── listings.js                # CRUD operations for property stays, filters, sorting, search
│   ├── reservations.js            # Booking creation, Razorpay order generation, HMAC verification, cancellation
│   ├── reviews.js                 # Review creation and cascade deletion
│   └── users.js                   # Local registration, email verification, login/logout, password resets
│
├── models/                        # Mongoose Data Models (Schemas & Virtuals)
│   ├── listing.js                 # Property schema with GeoJSON geometry, multi-photos, owner, and reviews ref
│   ├── reservation.js             # Booking schema with dates, status, Razorpay IDs, and cancellation fields
│   ├── review.js                  # Rating (1-5), comment, and author reference
│   └── user.js                    # User account schema with Passport-Local-Mongoose plugin & OAuth fields
│
├── routes/                        # Express Route definitions (Mapping HTTP verbs & paths to controllers)
│   ├── ai.js                      # Routes for /api/ai endpoints
│   ├── listing.js                 # Routes for /listings (index, show, create, edit, update, delete, search)
│   ├── reservation.js             # Routes for /reservations (create, verify payment, my bookings, cancel)
│   ├── review.js                  # Nested routes for /listings/:id/reviews
│   └── user.js                    # Routes for /signup, /login, /logout, /forgot-password, /verify-email
│
├── services/                      # Decoupled business and external service integrations
│   └── aiService.js               # Groq Cloud & Google Gemini integration: prompt engineering & JSON parsers
│
├── utils/                         # Reusable utility functions and custom error classes
│   ├── ExpressError.js            # Extends native Error with statusCode property
│   └── wrapAsync.js               # Async middleware wrapper catching rejected promises via next(err)
│
├── init/                          # Database seeding scripts (Development bootstrap)
│   ├── data.js                    # Sample listings seed dataset
│   └── index.js                   # Executable script inserting sample listings into MongoDB
│
├── public/                        # Static assets served directly to the browser
│   ├── css/
│   │   ├── style.css              # Custom site-wide styles, glassmorphism, responsive card grids
│   │   └── rating.css             # Star rating styles
│   └── js/
│       ├── map.js                 # Client-side Mapbox GL JS map initializer and marker setup
│       └── script.js              # Bootstrap client-side form validation script (needs-validation)
│
└── views/                         # Server-rendered EJS templates (Presentation Layer)
    ├── layouts/
    │   └── boilerplate.ejs        # Master layout wrapper: <head>, CDN links, navbar, flash alerts, footer
    ├── includes/
    │   ├── navbar.ejs             # Global sticky navigation bar with search bar & user menu
    │   ├── footer.ejs             # Global footer with 4 columns, copyright, and social links
    │   ├── flash.ejs              # Dismissible Bootstrap alerts for success/error flash messages
    │   └── header.ejs             # Reusable header component
    ├── listings/
    │   ├── index.ejs              # Main home page: filter bar, category carousel, property card grid
    │   ├── show.ejs               # Detailed stay view: gallery, AI chat, reviews, Mapbox map, booking sidebar
    │   ├── new.ejs                # Host property creation form with AI auto-fill assistant
    │   ├── edit.ejs               # Property edit form with existing photo previews
    │   └── error.ejs              # Error presentation page for 404s and 500s
    ├── reservations/
    │   ├── index.ejs              # Guest dashboard listing all past and upcoming reservations
    │   ├── new.ejs                # Dedicated booking form
    │   ├── success.ejs            # Payment confirmation page
    │   └── failed.ejs             # Payment failure fallback page
    └── users/
        ├── signup.ejs             # Registration form with Google button and password confirmation
        ├── login.ejs              # Login form with Google button and password reset link
        ├── forgot-password.ejs    # Email prompt for password reset link
        └── reset-password.ejs     # New password input form verifying reset token
```

---

## 5. Application Startup and Configuration

### Startup Sequence (`app.js`)
When `node app.js` is executed in the terminal:

1. **Environment Initialization (`app.js` lines 1–3)**:
   ```javascript
   if (process.env.NODE_ENV != "production") {
       require("dotenv").config();
   }
   ```
   If not running in production, `dotenv` reads `.env` and populates `process.env`.
2. **Express Application Instantiation (`app.js` lines 4–5)**:
   Express is created and assigned to `app`.
3. **Database Connection (`app.js` lines 41–51)**:
   Connects asynchronously to MongoDB Atlas using `mongoose.connect(process.env.ATLASDB_URL)`. Emits `"connected to DB"` on resolution.
4. **View Engine Setup (`app.js` lines 34–36)**:
   Sets view engine to `ejs`, views directory to `<root>/views`, and assigns `ejs-mate` as the layout engine.
5. **Body & Method Parsers (`app.js` lines 31–33)**:
   - `express.urlencoded({ extended: true })` parses HTML form submissions into `req.body`.
   - `express.json()` parses raw JSON payloads (AJAX calls).
   - `methodOverride("_method")` detects query parameter `?_method=PUT` or `DELETE` to simulate HTTP verbs from standard HTML forms.
6. **Session & MongoStore Initialization (`app.js` lines 71–90)**:
   Creates a `connect-mongo` storage instance connecting to Atlas with `touchAfter: 24 * 3600` (lazy session updates). Configures signed cookies with 7-day TTL (`maxAge`), `httpOnly: true` (XSS mitigation), and `sameSite: 'lax'`.
7. **Flash & Passport Middleware (`app.js` lines 96–101)**:
   Mounts `flash()`, `passport.initialize()`, and `passport.session()`.
8. **Authentication Strategies Configuration (`app.js` lines 104–191)**:
   - Configures `LocalStrategy` using `User.authenticate()` from `passport-local-mongoose`.
   - Configures `GoogleStrategy` with OAuth credentials (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `CALLBACK_URL`).
   - Defines `passport.serializeUser` (stores `user._id` in session) and `passport.deserializeUser` (fetches `User.findById(id)` on incoming requests).
9. **Global Context Locals Middleware (`app.js` lines 243–260)**:
   Sets `res.locals.success`, `res.locals.error`, and `res.locals.currUser = req.user || null` so all EJS templates have access to authentication state and alerts without manual controller injection.
10. **Router Mounting (`app.js` lines 272–315)**:
    Mounts Google OAuth endpoints, `/listings`, `/listings/:id/reviews`, `/reservations`, `/api/ai`, and `/` (user routes).
11. **Catch-All 404 & Global Error Middleware (`app.js` lines 317–327)**:
    Routes not matched by earlier handlers hit `app.all("*")` and forward an `ExpressError(404, "Page Not Found!")` to the 4-parameter error handler.
12. **Server Listening (`app.js` line 329)**:
    Listens on TCP port `8080`.

---

## 6. Frontend Execution Flow

The frontend utilizes a hybrid architecture: **Multi-Page Application (MPA)** with server-rendered EJS pages enriched with **Progressive Client-Side JavaScript enhancements (AJAX / Fetch API)**.

### Architectural Breakdown of Client Interaction
1. **Initial Page Load**:
   - The browser sends a `GET` request. Express executes controller logic, merges data into EJS templates, and delivers fully populated HTML and CSS.
   - External dependencies (`bootstrap.min.css`, `mapbox-gl.css`, `font-awesome`, `Google Fonts`) load concurrently from CDNs.
2. **Instant Form Validation (`public/js/script.js`)**:
   - Bootstrap's `.needs-validation` interceptor binds to forms. On submit, `form.checkValidity()` inspects native HTML5 constraints (`required`, `minlength`, `type="email"`). If invalid, `event.preventDefault()` halts transmission and adds `.was-validated`.
3. **Interactive Maps (`public/js/map.js`)**:
   - In `show.ejs`, server variables `mapToken` and `listing.geometry.coordinates` are serialized into the DOM.
   - `window.addEventListener('load')` initializes a `mapboxgl.Map`, mounts navigation controls, and anchors a custom marker with popup HTML.
4. **Dynamic AI Interactions (`views/listings/show.ejs` & `new.ejs`)**:
   - **Grounded Q&A**: Clicking *"Ask AI"* or pressing Enter sends a `POST` request with `{ listingId, question }` to `/api/ai/property-chat`. A CSS spinner activates. When JSON returns, the DOM is updated inline without reloading the page.
   - **Review Enhancer**: When a guest drafts rough bullet points in the review textarea, clicking *"AI Enhance Review"* sends an asynchronous request to `/api/ai/enhance-review` and dynamically updates `textarea.value`.
5. **Checkout & Payment Workflow (Razorpay SDK)**:
   - In `show.ejs`, date changes automatically compute day count, subtotal, 18% taxes, and total price.
   - Form submission sends an AJAX `POST` to `/reservations`. On receiving the Razorpay `orderId`, client JavaScript invokes `new Razorpay(options).open()`, presenting an overlay checkout modal.

---

## 7. Backend Execution Flow

Every request entering the Express backend follows a strict **Pipeline Architecture**:

```mermaid
flowchart LR
    Incoming[Incoming HTTP Request] --> ExpressParsers[Body & Cookie Parsers]
    ExpressParsers --> SessionMW[Session & Flash Middleware]
    SessionMW --> PassportMW[Passport Session Deserialization]
    PassportMW --> CustomLocals[Global res.locals Middleware]
    CustomLocals --> RouteMatcher[Route Matching Engine]
    RouteMatcher --> RouteGuards[Route Guards: isLoggedIn / isOwner / isReviewAuthor]
    RouteGuards --> PayloadValidator[Joi Schema Validation]
    PayloadValidator --> ControllerHandler[Controller Action]
    ControllerHandler --> DBQueries[Mongoose / External APIs]
    DBQueries --> Renderer[EJS Render or JSON Response]
    
    ControllerHandler -.->|Error Thrown| WrapAsync[wrapAsync Catch Handler]
    WrapAsync --> GlobalErrorHandler[Central Error Handling Middleware]
    GlobalErrorHandler --> ErrorView[Render error.ejs or JSON Error]
```

### The Role of `wrapAsync`
In Node.js, an unhandled rejection in an asynchronous route crashes the request or hangs the connection. StayEase solves this across all routes using `utils/wrapAsync.js`:
```javascript
module.exports = (fn) => {
    return (req, res, next) => {
        fn(req, res, next).catch(next);
    };
};
```
Any exception thrown inside an `async` controller (such as a database query timeout or missing document) is caught and passed to `next(err)`, cleanly propagating to the centralized error middleware.

---

## 8. Feature Inventory

| # | Feature Name | Primary Endpoint(s) | Primary Files Involved | User Action / Trigger |
|---|:---|:---|:---|:---|
| **F01** | Property Catalog & Filters | `GET /listings` | `routes/listing.js`, `controllers/listings.js`, `views/listings/index.ejs` | Visiting home page; submitting filter bar (city, price, BHK, furnishing, sort) |
| **F02** | Category Icon Navigation | `GET /listings/filter/:id` | `controllers/listings.js`, `views/listings/index.ejs` | Clicking top category icons (Trending, House, Flat, Cabin, etc.) |
| **F03** | AI Natural Language Search | `GET /listings/ai-search` | `controllers/listings.js`, `services/aiService.js`, `views/includes/navbar.ejs` | Typing freeform text into global navbar search pill |
| **F04** | Property Detail & Gallery | `GET /listings/:id` | `controllers/listings.js`, `models/listing.js`, `views/listings/show.ejs` | Clicking any property card on catalog |
| **F05** | Host New Property | `GET /listings/new`, `POST /listings` | `routes/listing.js`, `controllers/listings.js`, `cloudConfig.js`, `views/listings/new.ejs` | Clicking "Become a Host", uploading photos, submitting form |
| **F06** | AI Auto-Fill Listing | `POST /api/ai/generate-listing` | `controllers/ai.js`, `services/aiService.js`, `views/listings/new.ejs` | Typing rough text in Host form and clicking "Generate with AI" |
| **F07** | Edit & Delete Stay | `GET /listings/:id/edit`, `PUT /listings/:id`, `DELETE /listings/:id` | `middleware.js` (`isOwner`), `controllers/listings.js`, `views/listings/edit.ejs` | Host editing details or deleting owned property |
| **F08** | Interactive Map Location | Client Mapbox GL | `public/js/map.js`, `controllers/listings.js`, `views/listings/show.ejs` | Viewing property show page |
| **F09** | Reviews & Star Rating | `POST /listings/:id/reviews`, `DELETE /listings/:id/reviews/:reviewId` | `routes/review.js`, `controllers/reviews.js`, `views/listings/show.ejs` | Submitting a 1-5 star review; author deleting review |
| **F10** | AI Review Enhancer | `POST /api/ai/enhance-review` | `controllers/ai.js`, `services/aiService.js`, `views/listings/show.ejs` | Clicking "AI Enhance Review" in review box |
| **F11** | AI Review Sentiment Summary| `POST /api/ai/summarize-reviews` | `controllers/ai.js`, `services/aiService.js`, `views/listings/show.ejs` | Automatically loaded on property show page |
| **F12** | Grounded Property AI Chat | `POST /api/ai/property-chat` | `controllers/ai.js`, `services/aiService.js`, `views/listings/show.ejs` | Asking a question in "Ask AI About This Property" box |
| **F13** | Date Booking & Pricing | Client DOM Script | `views/listings/show.ejs` | Selecting check-in & check-out dates in sidebar |
| **F14** | Razorpay Payment Checkout | `POST /reservations`, `POST /reservations/verify-payment` | `controllers/reservations.js`, `models/reservation.js`, `views/listings/show.ejs` | Clicking "Reserve Now", completing payment in modal |
| **F15** | Reservation Dashboard | `GET /reservations/my-reservations`| `controllers/reservations.js`, `views/reservations/index.ejs` | Clicking "My Reservations" in user profile dropdown |
| **F16** | 1-Hour Free Cancellation | `POST /reservations/:id/cancel` | `controllers/reservations.js`, `views/reservations/index.ejs` | Clicking "Cancel Booking" on bookings dashboard |
| **F17** | User Registration & Verification | `GET /signup`, `POST /signup`, `GET /verify-email/:token` | `controllers/users.js`, `models/user.js`, `views/users/signup.ejs` | Registering new account; clicking email verification link |
| **F18** | Local Login & Logout | `GET /login`, `POST /login`, `POST /logout` | `routes/user.js`, `controllers/users.js`, `middleware.js` | Entering username & password; clicking logout |
| **F19** | Google OAuth 2.0 Auth | `GET /auth/google`, `GET /auth/google/callback` | `app.js`, `models/user.js`, `views/users/login.ejs` | Clicking "Continue with Google" |
| **F20** | Password Reset via Token | `GET /forgot-password`, `POST /forgot-password`, `POST /reset-password/:token` | `controllers/users.js`, `views/users/forgot-password.ejs`, `views/users/reset-password.ejs` | Submitting email; opening reset link from inbox |
| **F21** | Side-by-Side Stay Compare | `POST /api/ai/compare-properties`| `controllers/ai.js`, `services/aiService.js`, `views/listings/index.ejs` | Selecting "+ Compare" on cards and opening comparison bar |
| **F22** | Smart Recommendations | `GET /api/ai/recommendations` | `controllers/ai.js`, `services/aiService.js`, `views/listings/index.ejs` | Rendered on catalog load based on user budget and history |

---

## 9. Detailed End-to-End Explanation of Every Important Feature

### Feature 9.1: Comprehensive Real-World Filtering & Sorting (`F01`)
- **User Perspective**: The user views properties in Noida, specifies a budget of ₹10,000–₹25,000, selects 2 BHK, Fully Furnished, and sorts by "Price: Low to High".
- **Source Files**:
  - Request View: [`views/listings/index.ejs`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/views/listings/index.ejs)
  - Controller: [`controllers/listings.js`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/controllers/listings.js) lines 35–118
- **Detailed Step-by-Step Flow**:
  1. The user alters a dropdown. The form contains `onchange="this.form.submit()"`, sending a `GET /listings` request with query string parameters: `?location=Noida&minPrice=10000&maxPrice=25000&bedrooms=2&furnishing=Fully+Furnished&sort=price_asc`.
  2. `controllers/listings.js` extracts query parameters:
     ```javascript
     const { location, minPrice, maxPrice, bedrooms, furnishing, category, amenities, sort } = req.query;
     const conditions = [];
     ```
  3. **Location Query**: Constructs a case-insensitive regex `$or` condition spanning `location`, `title`, `country`, and `description`.
  4. **Price Query**: Constructs a unified `{ price: { $gte: minPrice, $lte: maxPrice } }` range object.
  5. **Bedrooms & Furnishing**: Matches numeric `bedrooms: Number(bedrooms)` and regex furnishing.
  6. **Sorting**: Chains `.sort({ price: 1 })` for `price_asc`, `.sort({ price: -1 })` for `price_desc`, or `.sort({ _id: -1 })` for `newest`.
  7. **Empty State Check**: If results are empty, `index.ejs` renders a "No Properties Found" placeholder with a "Reset All Filters" button.

---

### Feature 9.2: Natural Language AI Search (`F03`)
- **User Perspective**: In the navbar, a tenant types: *"Looking for a 2 BHK apartment in Noida under 20k with parking"*.
- **Source Files**:
  - Navbar Input: [`views/includes/navbar.ejs`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/views/includes/navbar.ejs)
  - Controller: [`controllers/listings.js`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/controllers/listings.js) lines 360–462 (`aiSearch`)
  - AI Service: [`services/aiService.js`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/services/aiService.js) lines 302–374 (`parseNaturalSearch`)
- **Detailed Step-by-Step Flow**:
  1. Form submits `GET /listings/ai-search?q=...`.
  2. `aiSearch` passes `q` to `parseNaturalSearch(q)`.
  3. `parseNaturalSearch` calls Groq (Llama-3.3-70b) or Gemini with a strict system prompt and JSON Schema:
     ```json
     {
       "maxPrice": 20000,
       "bedrooms": 2,
       "furnishing": null,
       "location": "Noida",
       "propertyType": "apartment",
       "amenities": ["parking"],
       "keywords": null
     }
     ```
  4. The output is sanitized and validated.
  5. The controller maps these constraints to a MongoDB query.
  6. The view renders with `interpretedTags` displayed as visual filter badges above the property grid.

---

### Feature 9.3: Host Property Creation with Categorized Multi-Image Uploads (`F05`)
- **User Perspective**: A logged-in host fills in property details, selects a cover image, attaches multiple room photos (Living Room, Bedroom, Kitchen), and clicks "Publish Property".
- **Source Files**:
  - Route: [`routes/listing.js`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/routes/listing.js) lines 41–43
  - Middleware: [`cloudConfig.js`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/cloudConfig.js), [`middleware.js`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/middleware.js) (`isLoggedIn`, `validateListing`)
  - Controller: [`controllers/listings.js`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/controllers/listings.js) lines 122–206 (`createListings`)
- **Detailed Step-by-Step Flow**:
  1. Multer intercepts `multipart/form-data` using `upload.fields([{ name: 'listing[image]', maxCount: 1 }, { name: 'listing[images]', maxCount: 10 }])`.
  2. Files stream directly to Cloudinary storage bucket `stayease_DEV`. Cloudinary returns CDN URLs and filenames.
  3. `validateListing` checks schema validity via Joi.
  4. `createListings` instantiates `new Listing(req.body.listing)` and sets `newListing.owner = req.user._id`.
  5. Pairs each uploaded file with its selected category tag (`Living Room`, `Bedroom`, etc.).
  6. Invokes Mapbox Geocoding service:
     ```javascript
     let response = await geocodingClient.forwardGeocode({
         query: req.body.listing.location,
         limit: 1
     }).send();
     newListing.geometry = response.body.features[0].geometry; // GeoJSON Point
     ```
  7. Saves document, flashes `"New Listing Created Successfully!"`, and redirects to `/listings`.

---

### Feature 9.4: Booking Reservation with Razorpay & Concurrency Protection (`F14`)
- **User Perspective**: A guest selects dates, reviews total price, clicks "Reserve Now", completes Razorpay payment, and receives a confirmed booking.
- **Source Files**:
  - Route: [`routes/reservation.js`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/routes/reservation.js)
  - Controller: [`controllers/reservations.js`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/controllers/reservations.js) lines 133–440
  - Client Checkout: [`views/listings/show.ejs`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/views/listings/show.ejs) lines 500–575
- **Detailed Step-by-Step Flow**:
  1. Browser executes AJAX `POST /reservations`.
  2. **Date Validation**: Ensures `checkIn >= today` and `checkOut > checkIn`.
  3. **Date Overlap / Concurrency Check**:
     ```javascript
     const existingOverlap = await Reservation.findOne({
         listing: listingId,
         status: { $in: ['confirmed', 'pending'] },
         checkIn: { $lt: dateValidation.checkOutDate },
         checkOut: { $gt: dateValidation.checkInDate }
     });
     ```
     If an existing booking overlaps, the request is rejected with a 400 error.
  4. Creates `Reservation` in MongoDB with `status: 'pending'`.
  5. Creates Razorpay Order via `razorpay.orders.create({ amount: totalPrice * 100, currency: "INR" })`.
  6. Returns `orderId` to browser, which opens `new Razorpay(options).open()`.
  7. On completion, Razorpay returns `razorpay_order_id`, `razorpay_payment_id`, and `razorpay_signature`.
  8. Browser submits these to `POST /reservations/verify-payment`.
  9. **HMAC Signature Verification**:
     ```javascript
     const body = razorpay_order_id + "|" + razorpay_payment_id;
     const expectedSignature = crypto
         .createHmac("sha256", process.env.RAZORPAY_KEY_SECRET)
         .update(body.toString())
         .digest("hex");
     ```
  10. If authentic, updates status to `'confirmed'` and stores `paymentId`. If forged, flags status as `'failed'`.

---

### Feature 9.5: 1-Hour Free Cancellation Policy (`F16`)
- **User Perspective**: A guest cancels a booking from their dashboard. If cancelled within 1 hour, a 100% full refund is approved; otherwise, it is marked non-refundable.
- **Source Files**:
  - Controller: [`controllers/reservations.js`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/controllers/reservations.js) lines 534–658 (`cancelReservation`)
  - View: [`views/reservations/index.ejs`](file:///d:/Web_Development/Major_Project%20%282%29/Major_Project/views/reservations/index.ejs)
- **Detailed Step-by-Step Flow**:
  1. Guest clicks "Cancel Booking" on `/reservations/my-reservations`.
  2. Controller verifies the authenticated user owns the reservation.
  3. Calculates elapsed time:
     ```javascript
     const hoursSinceBooking = (new Date() - new Date(reservation.createdAt)) / (1000 * 60 * 60);
     if (hoursSinceBooking <= 1) {
         refundAmount = reservation.totalPrice;
         cancellationFee = 0;
         cancellationReason = 'Cancelled within 1 hour (100% Refund Issued)';
         reservation.refundStatus = 'pending';
     } else {
         refundAmount = 0;
         cancellationFee = reservation.totalPrice;
         cancellationReason = 'Cancelled after 1 hour (Non-Refundable Policy Applied)';
         reservation.refundStatus = 'not_applicable';
     }
     ```
  4. Saves record and returns JSON or flash redirect.

---

## 10. Important Functions and Their Callers

| Function Signature | File Location | Invoked By / Callers | Key Parameters | Return Value / Side Effect |
| :--- | :--- | :--- | :--- | :--- |
| `index(req, res)` | `controllers/listings.js` | Router `GET /listings` | `req.query` (filters, sorting) | Renders `listings/index.ejs` with matching documents |
| `createListings(req, res)` | `controllers/listings.js` | Router `POST /listings` | `req.body.listing`, `req.files` | Geocodes address, creates listing in MongoDB, redirects |
| `aiSearch(req, res)` | `controllers/listings.js` | Router `GET /listings/ai-search` | `req.query.q` | Calls AI parser, queries MongoDB, renders search view |
| `createReservation(req, res)`| `controllers/reservations.js`| Router `POST /reservations` | `listingId`, dates, guests, price | Creates pending booking & Razorpay order |
| `verifyPayment(req, res)` | `controllers/reservations.js`| Router `POST /reservations/verify-payment` | Razorpay signature & IDs | Validates HMAC-SHA256 signature, updates booking to confirmed |
| `cancelReservation(req, res)`| `controllers/reservations.js`| Router `POST /reservations/:id/cancel` | `req.params.id` | Computes refund vs fee based on 1-hour policy |
| `callAiCompletion(opts)` | `services/aiService.js` | Internal helper in `aiService.js` | `systemPrompt`, `userPrompt`, `jsonMode` | Returns raw string completion from Groq or Gemini API |
| `parseNaturalSearch(q)` | `services/aiService.js` | `controllers/listings.js` (`aiSearch`) | Natural language string | Sanitized JSON with structured search filters |
| `answerPropertyQuery(l, q)` | `services/aiService.js` | `controllers/ai.js` (`propertyChat`) | Listing document & guest question | Factual answer strictly grounded in listing details |
| `isLoggedIn(req, res, next)` | `middleware.js` | Protected routes | HTTP request & session | Rejects unauthorized guests, saves `redirectUrl` |
| `isOwner(req, res, next)` | `middleware.js` | Edit/Update/Delete listing routes | `req.params.id`, `req.user` | Ensures non-owners cannot edit or delete stays |
| `isReviewAuthor(req, res, next)` | `middleware.js` | Delete review route | `reviewId`, `res.locals.currUser` | Ensures only the review's author can delete it |

---

## 11. Database and Data Flow

### Database Technology & Connection
- **Technology**: MongoDB Atlas (Cloud NoSQL document store).
- **Driver**: Mongoose ODM (`v8.5.1`).
- **Connection Logic (`app.js`)**:
  ```javascript
  const dbUrl = process.env.ATLASDB_URL;
  async function main() {
      await mongoose.connect(dbUrl);
  }
  ```

### Mongoose Schemas & Field Definitions

#### 1. Listing Schema (`models/listing.js`)
- `title` (*String, Required*): Name of the accommodation.
- `description` (*String*): Extended property description.
- `price` (*Number*): Nightly rate in Indian Rupees (INR).
- `location` (*String*): Locality or city name.
- `country` (*String*): Host country (defaults to India).
- `category` (*Number*): Category mapping (1: Trending, 2: House, 3: Apartment, 4: Cabin, 5: Castle, 6: Villa, 7: Beach, 8: Swimming Pool, 9: Mountain, 10: Hostel, etc.).
- `geometry` (*Object, Required*): GeoJSON Point with `coordinates: [longitude, latitude]`.
- `image` (*Object*): Main cover image containing `{ url, filename }`.
- `images` (*Array of Objects*): Categorized photo gallery: `[{ url, filename, category }]`.
- `owner` (*ObjectId*): Foreign key referencing `User`.
- `reviews` (*Array of ObjectIds*): References to `Review` documents.
- `bedrooms` (*Number*), `furnishing` (*String*), `amenities` (*[String]*), `highlights` (*[String]*).

#### 2. User Schema (`models/user.js`)
- `email` (*String, Required, Unique*): Normalized lowercase user email.
- `username` (*String*): Display handle.
- `googleId` (*String, Unique, Sparse*): External Google identifier for OAuth accounts.
- `isVerified` (*Boolean*): Email verification status.
- `verificationToken` & `verificationTokenExpires`: Cryptographic hex token for signup verification.
- `resetPasswordToken` & `resetPasswordExpires`: Password recovery token (1-hour expiry).
- `preferences`: User search criteria (max budget, preferred location).
- **Plugins**: `passportLocalMongoose` automatically adds username, hash, and salt fields.

#### 3. Review Schema (`models/review.js`)
- `comment` (*String*): Textual feedback from guest.
- `rating` (*Number, 1 to 5*): Numeric star score.
- `createdAt` (*Date*): Timestamp defaults to `Date.now()`.
- `author` (*ObjectId*): Reference to `User`.

#### 4. Reservation Schema (`models/reservation.js`)
- `listing` (*ObjectId, Required*): Reference to `Listing`.
- `user` (*ObjectId, Required*): Reference to `User`.
- `checkIn` & `checkOut` (*Date, Required*): Stay duration.
- `numberOfGuests` (*Number, Min: 1*): Guest headcount.
- `totalPrice` (*Number, Min: 0*): Final paid sum inclusive of 18% taxes.
- `status` (*String, Enum*): `"pending"`, `"confirmed"`, `"failed"`, `"cancelled"`.
- `orderId` & `paymentId`: Razorpay transaction references.
- `refundAmount`, `cancellationFee`, `cancellationReason`, `refundStatus`.

### Cascade Deletion Middleware (`models/listing.js`)
When a listing is deleted, all associated reviews are cleaned up via a post-hook:
```javascript
listingSchema.post("findOneAndDelete", async (listing) => {
    if (listing) {
        await Review.deleteMany({ _id: { $in: listing.reviews } });
    }
});
```

---

## 12. Authentication and Security

### 12.1 Local Authentication
- Implemented via `passport-local` and `passport-local-mongoose`.
- Passwords are never stored in plaintext. They are salted and hashed using PBKDF2 with SHA-512.
- User creation:
  ```javascript
  const newUser = new User({ email, username });
  const registeredUser = await User.register(newUser, password);
  ```

### 12.2 Google OAuth 2.0 Flow
1. Guest clicks "Continue with Google" (`GET /auth/google`).
2. Redirects to Google consent screen requesting profile and email.
3. Google redirects back to `/auth/google/callback`.
4. Strategy verifies identity:
   - If user exists by email or `googleId`, updates metadata.
   - If user is new, provisions a new account with `isVerified: true`.
5. Establishes session and logs the user in.

### 12.3 Email Verification Flow
1. On signup, crypto generates a 20-byte random hex string:
   ```javascript
   const verificationToken = crypto.randomBytes(20).toString('hex');
   registeredUser.verificationToken = verificationToken;
   registeredUser.verificationTokenExpires = Date.now() + 24 * 3600000;
   ```
2. Sends email with link to `/verify-email/:token`.
3. Clicking link sets `isVerified: true` and clears the token.

### 12.4 Password Reset Security
1. Request via `POST /forgot-password` generates a token valid for 1 hour.
2. Link sent to registered email address.
3. `POST /reset-password/:token` validates expiry:
   ```javascript
   const user = await User.findOne({
       resetPasswordToken: req.params.token,
       resetPasswordExpires: { $gt: Date.now() }
   });
   await user.setPassword(req.body.password);
   ```

### 12.5 Access Control Middleware (`middleware.js`)
- `isLoggedIn`: Ensures `req.isAuthenticated()` is true before accessing protected routes (`/listings/new`, `/reservations`, etc.). Remembers intended URL in `req.session.redirectUrl`.
- `isOwner`: Validates `listing.owner.equals(req.user._id)` before permitting edits or deletions.
- `isReviewAuthor`: Validates `review.author.equals(req.user._id)` before permitting review deletion.

---

## 13. APIs and External Integrations

```mermaid
flowchart TD
    App[StayEase Express Server]
    
    App -->|Forward Geocoding| Mapbox[Mapbox API]
    App -->|Upload & Transform Images| Cloudinary[Cloudinary CDN]
    App -->|Order Creation & Verification| Razorpay[Razorpay API]
    App -->|Account Verification & Password Reset| Gmail[Google SMTP / Nodemailer]
    App -->|OAuth 2.0 Authentication| GoogleAuth[Google Identity API]
    App -->|Structured AI Completions| GroqGemini[Groq Llama 3.3 / Google Gemini]
```

1. **Mapbox Geocoding SDK**: Converts textual locations into longitude/latitude coordinates.
2. **Cloudinary**: Stores listing photos. `cloudConfig.js` sets the target folder to `stayease_DEV` with allowed formats (`png`, `jpg`, `jpeg`).
3. **Razorpay Payments**:
   - Server initializes `new Razorpay({ key_id, key_secret })`.
   - Orders are created server-side in paise (`price * 100`).
   - Signatures are verified using HMAC-SHA256.
4. **Groq / Google Gemini AI Engine (`services/aiService.js`)**:
   - Groq API endpoint: `https://api.groq.com/openai/v1/chat/completions` (model: `llama-3.3-70b-versatile`).
   - Google Gemini endpoint: `https://generativelanguage.googleapis.com/v1beta/models/...:generateContent`.
   - Prompts enforce strict guardrails: zero hallucinations, structured JSON Schema mode, and factual grounding.

---

## 14. Error Handling and Debugging

### Centralized Error Pipeline
The application uses a custom error class (`utils/ExpressError.js`):
```javascript
class ExpressError extends Error {
    constructor(statusCode, message) {
        super();
        this.statusCode = statusCode;
        this.message = message;
    }
}
```

### Global Error Handler (`app.js` lines 323–327)
```javascript
app.use((err, req, res, next) => {
    let { statusCode = 500, message = "something went wrong!" } = err;
    res.status(statusCode).render("listings/error.ejs", { message });
});
```

### Joi Schema Validation Error Handling
When a user attempts to bypass client-side validation, Joi intercepts the request body:
```javascript
module.exports.validateListing = async (req, res, next) => {
    let { error } = listingSchema.validate(req.body);
    if (error) {
        let errMsg = error.details.map((el) => el.message).join(",");
        throw new ExpressError(400, errMsg);
    } else {
        next();
    }
};
```

---

## 15. How to Run, Test, Build, and Deploy

### Prerequisites
- Node.js (version 20.x or higher)
- Active MongoDB connection string (MongoDB Atlas or local MongoDB)
- Third-party accounts for Mapbox, Cloudinary, Razorpay, and Groq/Gemini

### Step-by-Step Local Setup

1. **Clone & Install Dependencies**:
   ```bash
   git clone <repo-url>
   cd Major_Project
   npm install
   ```

2. **Environment Variables Configuration**:
   Create a `.env` file in the root directory:
   ```ini
   NODE_ENV=development
   PORT=8080
   ATLASDB_URL=mongodb+srv://<username>:<password>@cluster0.mongodb.net/stayease?retryWrites=true&w=majority
   SECRET=your_super_secret_session_key
   CLOUD_NAME=your_cloudinary_cloud_name
   CLOUD_API_KEY=your_cloudinary_api_key
   CLOUD_API_SECRET=your_cloudinary_api_secret
   MAP_TOKEN=pk.your_mapbox_public_token
   RAZORPAY_KEY_ID=rzp_test_your_key_id
   RAZORPAY_KEY_SECRET=your_razorpay_key_secret
   GOOGLE_CLIENT_ID=your_google_client_id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your_google_client_secret
   CALLBACK_URL=http://localhost:8080/auth/google/callback
   EMAIL_USER=your_email@gmail.com
   EMAIL_PASS=your_gmail_app_password
   AI_PROVIDER=groq
   AI_API_KEY=gsk_your_groq_api_key
   AI_MODEL=llama-3.3-70b-versatile
   ```

3. **Database Seeding (Optional)**:
   ```bash
   node init/index.js
   ```

4. **Start the Application**:
   ```bash
   node app.js
   # Or using nodemon for hot-reloading:
   npx nodemon app.js
   ```
   Open your browser to: `http://localhost:8080`

### Production Deployment (e.g., Render / Railway / Heroku)
- Set `NODE_ENV=production` in the deployment dashboard.
- Update `CALLBACK_URL` to match your production domain: `https://your-domain.onrender.com/auth/google/callback`.
- `app.js` automatically enables `app.set('trust proxy', 1)` and secure cookie flags when `NODE_ENV === 'production'`.

---

## 16. How to Modify Existing Features

### Example: Adding a New Amenity Tag (e.g., "EV Charging Station")
1. **Update Mongoose Model (`models/listing.js`)**:
   Verify that `amenities: [String]` allows arbitrary amenity strings (it does).
2. **Update Joi Validation (`schema.js`)**:
   Verify that `amenities: Joi.array().items(Joi.string())` permits the new entry.
3. **Update Creation & Edit Views (`views/listings/new.ejs` & `views/listings/edit.ejs`)**:
   Add an option or checkbox for "EV Charging Station".
4. **Update Filter Bar (`views/listings/index.ejs`)**:
   Add a quick-filter badge or dropdown option for `amenities=EV+Charging+Station`.

---

## 17. How to Implement a New Feature

### Blueprint: Adding a "Wishlist / Saved Properties" Feature
1. **Modify User Model (`models/user.js`)**:
   ```javascript
   wishlist: [{
       type: Schema.Types.ObjectId,
       ref: "Listing"
   }]
   ```
2. **Create Controller Method (`controllers/users.js`)**:
   ```javascript
   async function toggleWishlist(req, res) {
       const { listingId } = req.body;
       const user = await User.findById(req.user._id);
       const index = user.wishlist.indexOf(listingId);
       if (index > -1) {
           user.wishlist.splice(index, 1);
       } else {
           user.wishlist.push(listingId);
       }
       await user.save();
       res.json({ success: true, inWishlist: index === -1 });
   }
   ```
3. **Register Route (`routes/user.js`)**:
   ```javascript
   router.post("/wishlist/toggle", isLoggedIn, wrapAsync(toggleWishlist));
   ```
4. **Update View (`views/listings/index.ejs` & `show.ejs`)**:
   Add a heart icon button with an AJAX `fetch('/wishlist/toggle')` click handler.

---

## 18. Technical Concepts Explained Through Project Examples

### 1. Model-View-Controller (MVC) Pattern
- **Model** (`models/listing.js`): Defines data structure and database schema.
- **View** (`views/listings/index.ejs`): Renders visual HTML markup for the browser.
- **Controller** (`controllers/listings.js`): Coordinates actions between the Model and View.

### 2. Middleware & the Pipeline Pattern
In Express, middleware functions execute sequentially. For example, when updating a listing:
`PUT /listings/:id` $\rightarrow$ `isLoggedIn` $\rightarrow$ `isOwner` $\rightarrow$ `upload.fields(...)` $\rightarrow$ `validateListing` $\rightarrow$ `updateListings`. If `isOwner` fails, the pipeline halts immediately and never reaches `updateListings`.

### 3. Cryptographic Signatures (HMAC-SHA256)
In `controllers/reservations.js`, payment security does not rely solely on the browser saying "payment succeeded". The server takes the `order_id` and `payment_id`, computes an HMAC-SHA256 hash using the secret key, and compares it with Razorpay's signature. This guarantees the request cannot be forged.

### 4. GeoJSON Coordinates & Mapping
GeoJSON represents geographic features using the coordinate order `[longitude, latitude]`. When Mapbox forward-geocodes an address, it returns coordinates in this format, which are stored directly in MongoDB.

---

## 19. Technical Review and Recommended Improvements

### Strengths
- **Clean Separation of Concerns**: Strictly adheres to the MVC architecture.
- **Defense in Depth**: Combines client-side form validation, Joi server-side schema validation, and Mongoose schema constraints.
- **AI Integration**: AI prompts enforce JSON Schema output, and Q&A is strictly grounded in property context to prevent hallucinations.
- **Payment Verification**: Server-side HMAC validation ensures payment integrity.

### Recommended Improvements

| Priority | Issue / Area | Impact | Recommended Solution |
| :--- | :--- | :--- | :--- |
| **High** | Razorpay Key Expose in `show.ejs` & `new.ejs` | The test key was previously hardcoded in client HTML | **RESOLVED**: Dynamically injected via `res.locals.razorpayKeyId = process.env.RAZORPAY_KEY_ID` |
| **Medium** | Rate Limiting on AI & Auth Endpoints | Risk of DoS or quota exhaustion on `/api/ai/*` | Mount `express-rate-limit` (e.g., 50 requests per 15 minutes) |
| **Medium** | Automated Testing Suite | `npm test` currently exits with an error | Implement integration tests using Jest and Supertest |
| **Low** | Pagination on Listings Catalog | Loading all listings at once can degrade performance at scale | Implement cursor-based or offset pagination (`limit(12).skip(page * 12)`) |

---

## 20. Common Interview Questions with Grounded Answers

### Q1: How does your application authenticate users, and how does it prevent session hijacking?
> **Answer**:  
> "StayEase uses Passport.js with two strategies: Local Strategy (salted and hashed passwords via PBKDF2) and Google OAuth 2.0. Sessions are managed using `express-session` backed by `connect-mongo`. Cookies are signed using a secret key, marked `httpOnly: true` to prevent access via JavaScript XSS attacks, and set to `sameSite: 'lax'` to mitigate CSRF risks. In production, the `secure: true` flag ensures cookies are only transmitted over HTTPS."

### Q2: How did you implement real-time payment processing and prevent tampered amounts?
> **Answer**:  
> "We use Razorpay's order-based workflow. When a guest clicks 'Reserve Now', the server validates the booking dates, calculates the exact total price, and creates an order using the Razorpay SDK. Once the user pays via the checkout modal, Razorpay returns a payment ID and signature. Our server recalculates the HMAC-SHA256 hash of `order_id|payment_id` using our secret key. Only if the signature matches does the booking status update to `'confirmed'`."

### Q3: How do you prevent AI hallucinations in your property assistant?
> **Answer**:  
> "We use context grounding. In `services/aiService.js`, the AI prompt is injected with the specific listing's details—price, amenities, bedrooms, and reviews. The system prompt enforces strict rules: the model is forbidden from extrapolating or inventing facts not in the context. If an answer cannot be determined from the listing data, it is instructed to respond with a standardized fallback."

---

## 21. Practical Exercises and Debugging Challenges

### Challenge 1: Trace a 403 Forbidden on Listing Edit
- **Symptom**: A user clicks "Edit" on a stay and is redirected to `/listings` with an error flash message: *"You don't have permission to perform this action"*.
- **Investigation**: Open `middleware.js` and inspect the `isOwner` function. Compare `listing.owner._id.toString()` with `req.user._id.toString()`.
- **Learning Takeaway**: Understand how ObjectIds must be converted to strings for accurate comparisons.

### Challenge 2: Test Price Filter Boundaries
- **Task**: Use the browser filter bar to search for stays between ₹1,500 and ₹3,000. Open the MongoDB query log or run `scratch/testFilter.js` to see the generated `$gte` and `$lte` query objects.
- **Learning Takeaway**: Learn how Mongoose converts URL query string parameters into typed database filters.

---

## 22. Glossary of Technical Terms

- **MVC (Model-View-Controller)**: Software design pattern separating data models, user interface templates, and request handling logic.
- **ODM (Object Data Modeling)**: Library (like Mongoose) that maps JavaScript objects to MongoDB documents.
- **HMAC (Hash-based Message Authentication Code)**: Cryptographic signature used to verify data integrity and authenticity.
- **GeoJSON**: Standard format for encoding geographic data structures (points, polygons) using coordinate pairs `[longitude, latitude]`.
- **PBKDF2**: Key derivation function that applies a pseudorandom function to input passwords alongside salt values across thousands of iterations to resist brute-force attacks.
- **JWT vs. Stateful Session**: StayEase uses stateful sessions stored in MongoDB, referencing a signed cookie ID, rather than stateless JSON Web Tokens.

---

## 23. Topics That Remain Unverified or Need Further Investigation

- **Live SMTP Server Credentials**: Verified Nodemailer configuration in `controllers/users.js`, but actual email delivery depends on active credentials in `.env`.
- **Live Razorpay Webhook Callbacks**: Payment verification is currently handled via direct client-to-server POST verification. Webhook listener endpoints for asynchronous offline payment reconciliation (e.g., bank transfer delays) are not currently implemented.
- **Production SSL & Reverse Proxy**: Verified `app.set('trust proxy', 1)` in `app.js`; actual HTTPS redirection depends on edge proxy configuration (e.g., Cloudflare, Nginx, or Render).

---
*End of Project Learning Guide — StayEase Platform*
