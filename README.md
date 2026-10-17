# StayEase — AI-Assisted Smart Property Rental & Booking Platform

**Positioning Statement**: *"StayEase is an AI-assisted property rental and booking platform that integrates Artificial Intelligence into selected stages of the rental workflow to reduce repetitive manual effort for property owners and tenants while retaining a conventional web interface and user control."*

---

## 1. Project Overview & Problem Statement

### Problem
Traditional property rental platforms require users to manually perform repetitive, time-consuming tasks:
- **Property Owners**: Manually write listing titles, long descriptions, format pricing, and check listing quality.
- **Tenants**: Manually adjust multiple drop-down filter menus or struggle to phrase natural property searches.
- **Inquiries**: Tenants frequently ask repetitive questions about property details (parking, furnishing, policies) that require searching through listing text.

### Solution
StayEase enhances the traditional web rental experience with a **hybrid UX**:
1. **Traditional Interface**: Full search, filters, property cards, detailed views, booking flow, host dashboard, and reviews remain primary.
2. **AI Assistance**: Contextual AI features act as an optional assistant (listing generation, natural-language search interpretation, grounded property Q&A, quality checks, recommendations, and side-by-side trade-off comparisons).

---

## 2. Technology Stack

- **Backend**: Node.js, Express.js
- **Database**: MongoDB (Mongoose ORM)
- **Frontend / Templating**: EJS (`ejs-mate` layouts, Bootstrap 5, FontAwesome)
- **AI Service Layer**: Google Gemini REST API (v1beta) via `axios`
- **Authentication**: Passport.js (`passport-local`, `passport-google-oauth20`, `connect-mongo` sessions)
- **Maps & Media**: Mapbox SDK, Multer + Cloudinary
- **Payments**: Razorpay, Stripe

---

## 3. Architecture & Data Flow Diagram

```text
               +----------------------------------+
               |        Tenant / Owner (Browser)   |
               +----------------------------------+
                                |
                   HTTP GET/POST / EJS Views
                                v
               +----------------------------------+
               |       Express Web Server         |
               |      (app.js & Controllers)      |
               +----------------------------------+
                   /                         \
    Data Queries  /                           \  AI Requests
                 v                             v
     +-----------------------+     +--------------------------+
     |     MongoDB Atlas     |     |   services/aiService.js  |
     | (Listings, Users, etc)|     +--------------------------+
     +-----------------------+                 |
                                               v  (Server-Side REST)
                                   +--------------------------+
                                   |    Google Gemini API     |
                                   +--------------------------+
```

---

## 4. Key AI Features

### Phase 1 — Core AI Features
1. **AI Property Listing Assistant (Host)**:
   - Page: `/listings/new`
   - Paste natural text $\rightarrow$ Gemini extracts `title`, `description`, `price`, `location`, `category`, `bedrooms`, `furnishing`, `amenities`, `highlights`.
   - Preview card with **"Apply Suggestions to Form"** button auto-fills form fields without auto-submitting.
2. **AI Natural Language Property Search (Tenant)**:
   - Page: `/listings/ai-search?q=...`
   - Translates inputs like *"2 BHK furnished flat in Noida under ₹18,000 with parking"* into MongoDB queries.
   - Renders **Interpreted Preferences** badges (`✓ Under ₹18,000`, `✓ 2 BHK`, `✓ Furnished`).
   - Falls back gracefully to standard search if AI is unavailable.
3. **Property-Specific AI Assistant (Tenant)**:
   - Page: `/listings/:id`
   - Answers questions strictly grounded in current listing details & reviews.
   - Responds *"I don't have enough information in this listing to answer that."* for unlisted details.

### Phase 2 — Optional Enhancements
4. **Personalized Recommendations**:
   - Deterministic scoring engine (Budget 30% + Location 25% + Category 15% + Bedrooms 15% + Amenities 15%) + Gemini natural language rationale.
5. **Listing Completeness Checker**:
   - Page: `/listings/:id/edit`
   - Calculates listing quality score (0-100%) and actionable tips to improve property appeal.
6. **Property Comparison Assistant**:
   - Select 2-4 properties $\rightarrow$ side-by-side comparison table + Gemini factual trade-off summary.

---

## 5. Environment Variables (`.env`)

```env
ATLASDB_URL=mongodb+srv://...
SECRET=your_session_secret
MAP_TOKEN=your_mapbox_token

# AI Provider Configuration (Supports both Google Gemini & Groq Cloud API)
AI_PROVIDER=groq  # or 'gemini'
AI_API_KEY=gsk_your_groq_api_key_here
AI_MODEL=llama-3.3-70b-versatile  # or 'gemini-2.5-flash' for Gemini
```

---

## 6. API Documentation

| Endpoint | Method | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST /api/ai/generate-listing` | POST | Authenticated | Generate structured property fields from natural description |
| `POST /api/ai/parse-search` | POST | Public | Parse natural language search query into JSON criteria |
| `GET /listings/ai-search?q=...` | GET | Public | Execute AI-parsed query against MongoDB & render results |
| `POST /api/ai/property-chat` | POST | Public | Answer question about specific property strictly using database context |
| `POST /api/ai/check-listing` | POST | Authenticated | Evaluate listing completeness score & return suggestions |
| `POST /api/ai/compare-properties` | POST | Public | Side-by-side comparison table + AI trade-off summary |
| `GET /api/ai/recommendations` | GET | Public | Fetch personalized recommendations with match score & rationale |

---

## 7. Setup & Local Installation

1. **Clone & Install Dependencies**:
   ```bash
   git clone <repository-url>
   cd Major_Project
   npm install
   ```

2. **Configure Environment**:
   Create a `.env` file in the root directory with your MongoDB Atlas URL, Mapbox token, and Google Gemini API key.

3. **Start the Application**:
   ```bash
   node app.js
   ```
   Open browser at `http://localhost:8080`.

---

## 8. MCA Research & Evaluation Metrics

This project evaluates whether AI assistance reduces user effort across key rental lifecycle stages:
1. **Property Creation Efficiency**: Time saved creating a listing manually vs. using AI prompt generation.
2. **Search Interaction Effort**: Number of filter clicks required vs. single natural-language query.
3. **Response Groundedness**: 100% factual response compliance (refusal to hallucinate missing policies).
