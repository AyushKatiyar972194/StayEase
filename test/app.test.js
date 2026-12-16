process.env.SKIP_MONGO_STORE = "true";
process.env.NODE_ENV = "test";

const test = require("node:test");
const assert = require("node:assert/strict");
const crypto = require("node:crypto");
const fs = require("node:fs");
const path = require("node:path");
const http = require("node:http");
const ejs = require("ejs");

const {
    escapeRegex,
    wantsJson,
    normalizeStringList,
    sanitizeRedirectUrl,
} = require("../utils/helpers.js");
const { createRateLimiter } = require("../utils/rateLimiter.js");
const { listingSchema, reviewSchema } = require("../schema.js");
const { buildListingFilterQuery, buildCategoryCondition } = require("../controllers/listings.js");
const {
    validateDates,
    computeServerPrice,
    calculateCancellationPolicy,
    verifyRazorpaySignature,
} = require("../controllers/reservations.js");
const { evaluateListingQuality, mapPropertyTypeToCategory } = require("../services/aiService.js");
const Review = require("../models/review.js");
const Reservation = require("../models/reservation.js");
const User = require("../models/user.js");
const app = require("../app.js");

test("Google OAuth safely updates legacy user document where name is a plain string", () => {
    const legacyDoc = User.hydrate({
        _id: "507f1f77bcf86cd799439099",
        email: "admin@example.com",
        username: "admin",
        name: "Admin"
    });
    assert.equal(legacyDoc.fullName, "Admin");
    assert.doesNotThrow(() => {
        app.applyGoogleProfileToUser(legacyDoc, {
            id: "google-123",
            displayName: "Ayush Katiyar",
            name: { givenName: "Ayush", familyName: "Katiyar" }
        });
    });
    assert.equal(legacyDoc.googleId, "google-123");
    assert.equal(legacyDoc.isVerified, true);
    assert.equal(legacyDoc.name.givenName, "Admin");
    assert.equal(legacyDoc.name.familyName, "Katiyar");
    assert.equal(legacyDoc.validateSync(), undefined);
});

test("vercel entrypoint and config are valid for native Express deploy", () => {
    const vercelCfg = JSON.parse(fs.readFileSync(path.join(__dirname, "../vercel.json"), "utf8"));
    assert.equal(typeof vercelCfg, "object");
    assert.equal(typeof app, "function");
});

test("helpers: escapeRegex prevents invalid regex syntax errors", () => {
    const raw = "C++ (Sector 62) [Noida]?*";
    const escaped = escapeRegex(raw);
    assert.doesNotThrow(() => new RegExp(escaped, "i"));
    assert.equal(new RegExp(escaped, "i").test(raw), true);
});

test("helpers: sanitizeRedirectUrl blocks protocol-relative or external URLs", () => {
    assert.equal(sanitizeRedirectUrl("/listings/123"), "/listings/123");
    assert.equal(sanitizeRedirectUrl("//evil.com"), "/listings");
    assert.equal(sanitizeRedirectUrl("https://evil.com"), "/listings");
    assert.equal(sanitizeRedirectUrl("/\\evil.com"), "/listings");
});

test("helpers: wantsJson safely handles missing Accept header", () => {
    assert.equal(wantsJson({ headers: {} }), false);
    assert.equal(wantsJson({ xhr: true, headers: {} }), true);
    assert.equal(wantsJson({ headers: { accept: "application/json" } }), true);
    assert.equal(wantsJson({ originalUrl: "/api/ai/check-listing", headers: {} }), true);
});

test("helpers: normalizeStringList flattens arrays and CSV strings", () => {
    assert.deepEqual(normalizeStringList("WiFi, Parking , Balcony "), ["WiFi", "Parking", "Balcony"]);
    assert.deepEqual(normalizeStringList(["WiFi, AC", "Pool"]), ["WiFi", "AC", "Pool"]);
    assert.deepEqual(normalizeStringList(""), []);
});

test("schema: listingSchema accepts both single-string and array imageCategories & amenities", () => {
    const base = {
        listing: {
            title: "Cozy 2 BHK in Noida",
            description: "Spacious flat with balcony near metro station",
            location: "Sector 62, Noida",
            country: "India",
            price: 2500,
            category: "3",
            bedrooms: 2,
            furnishing: "Semi-Furnished",
            imageCategories: "Living Room",
            amenities: "WiFi, Parking"
        }
    };
    const singleResult = listingSchema.validate(base);
    assert.equal(singleResult.error, undefined);

    const arrayResult = listingSchema.validate({
        listing: {
            ...base.listing,
            imageCategories: ["Living Room", "Bedroom"],
            amenities: ["WiFi", "Parking"]
        }
    });
    assert.equal(arrayResult.error, undefined);
});

test("listings filter: 3+ BHK uses $gte, inverted prices swap, special chars are escaped, categories 17/18 map", () => {
    const query = buildListingFilterQuery({
        location: "Sector [62]+",
        minPrice: "5000",
        maxPrice: "2000",
        bedrooms: "3",
        furnishing: "Fully Furnished",
        category: "17",
        amenities: "WiFi, Parking"
    });
    assert.ok(Array.isArray(query.$and));
    const priceCond = query.$and.find((c) => c.price);
    assert.deepEqual(priceCond.price, { $gte: 2000, $lte: 5000 });

    const bhkCond = query.$and.find((c) => c.bedrooms);
    assert.deepEqual(bhkCond.bedrooms, { $gte: 3 });

    const cat17 = buildCategoryCondition("17");
    assert.ok(cat17.$or.some((clause) => clause.title && clause.title.test("Pet Friendly Home")));

    const cat18 = buildCategoryCondition("18");
    assert.ok(cat18.$or.some((clause) => clause.title && clause.title.test("Family Villa")));
});

test("reservations: validateDates rejects past or invalid ranges and computes nights", () => {
    const tomorrow = new Date(Date.now() + 86400000).toISOString().split("T")[0];
    const dayAfter = new Date(Date.now() + 3 * 86400000).toISOString().split("T")[0];
    const validRes = validateDates(tomorrow, dayAfter);
    assert.equal(validRes.valid, true);
    assert.equal(validRes.nights, 2);

    const yesterday = new Date(Date.now() - 86400000).toISOString().split("T")[0];
    assert.equal(validateDates(yesterday, tomorrow).valid, false);
    assert.equal(validateDates(dayAfter, tomorrow).valid, false);
    assert.equal(validateDates(tomorrow, tomorrow).valid, false);
});

test("reservations: computeServerPrice enforces subtotal + 18% GST and rejects invalid values", () => {
    const pricing = computeServerPrice(1000, 2);
    assert.deepEqual(pricing, { subtotal: 2000, taxes: 360, totalPrice: 2360 });
    assert.equal(computeServerPrice(0, 2), null);
    assert.equal(computeServerPrice(-500, 2), null);
    assert.equal(computeServerPrice(1000, 0), null);
});

test("reservations: verifyRazorpaySignature validates genuine HMAC and rejects tampering", () => {
    const secret = "test_razorpay_secret";
    const orderId = "order_ABC123";
    const paymentId = "pay_XYZ789";
    const validSig = crypto.createHmac("sha256", secret).update(`${orderId}|${paymentId}`).digest("hex");

    assert.equal(verifyRazorpaySignature(orderId, paymentId, validSig, secret), true);
    assert.equal(verifyRazorpaySignature(orderId, paymentId, "forged_sig", secret), false);
    assert.equal(verifyRazorpaySignature(orderId, "pay_OTHER", validSig, secret), false);
});

test("reservations: calculateCancellationPolicy enforces 1-hour & pre-check-in rules", () => {
    const now = new Date("2026-12-20T12:00:00Z");
    const futureCheckIn = new Date("2026-12-25T14:00:00Z");
    const pastCheckIn = new Date("2026-12-19T14:00:00Z");

    const within1Hr = calculateCancellationPolicy({
        status: "confirmed",
        totalPrice: 2360,
        createdAt: new Date("2026-12-20T11:30:00Z"),
        checkIn: futureCheckIn
    }, now);
    assert.equal(within1Hr.refundAmount, 2360);
    assert.equal(within1Hr.cancellationFee, 0);

    const after1Hr = calculateCancellationPolicy({
        status: "confirmed",
        totalPrice: 2360,
        createdAt: new Date("2026-12-20T09:00:00Z"),
        checkIn: futureCheckIn
    }, now);
    assert.equal(after1Hr.refundAmount, 0);
    assert.equal(after1Hr.cancellationFee, 2360);

    const afterCheckIn = calculateCancellationPolicy({
        status: "confirmed",
        totalPrice: 2360,
        createdAt: new Date("2026-12-20T11:50:00Z"),
        checkIn: pastCheckIn
    }, now);
    assert.equal(afterCheckIn.refundAmount, 0);
});

test("models: Review createdAt uses function reference Date.now and Reservation declares verification fields", () => {
    const createdAtDefault = Review.schema.path("createdAt").defaultValue;
    assert.equal(typeof createdAtDefault, "function");
    assert.ok(Reservation.schema.path("paymentError"));
    assert.ok(Reservation.schema.path("paymentVerifiedAt"));
});

test("aiService: evaluateListingQuality scores complete vs incomplete listings", () => {
    const complete = evaluateListingQuality({
        title: "Modern 2 BHK Flat with Balcony",
        description: " ".repeat(0) + "A bright spacious flat located near Metro station with modular kitchen power backup dedicated parking elevator balcony quiet family neighborhood and fast internet connectivity all day long.",
        price: 2500,
        location: "Noida",
        country: "India",
        category: 3,
        bedrooms: 2,
        amenities: ["WiFi", "Parking"]
    });
    assert.equal(complete.score, 100);
    assert.equal(mapPropertyTypeToCategory("Villa"), 6);
});

test("rateLimiter enforces max threshold", () => {
    const limiter = createRateLimiter({ windowMs: 60000, max: 2, message: "Limited" });
    let nextCalls = 0;
    let statusCalled = null;
    const req = { ip: "127.0.0.1", originalUrl: "/api/ai/parse-search", headers: { accept: "application/json" } };
    const res = {
        set: () => {},
        status: (code) => { statusCalled = code; return { json: (body) => body }; }
    };
    limiter(req, res, () => { nextCalls += 1; });
    limiter(req, res, () => { nextCalls += 1; });
    limiter(req, res, () => { nextCalls += 1; });
    assert.equal(nextCalls, 2);
    assert.equal(statusCalled, 429);
});

test("EJS views compile and render cleanly without syntax errors", async () => {
    const viewsDir = path.join(__dirname, "../views");
    const sampleListing = {
        _id: "507f1f77bcf86cd799439011",
        id: "507f1f77bcf86cd799439011",
        title: "Test Villa",
        description: "Nice place near beach",
        price: 2500,
        location: "Goa",
        country: "India",
        category: 6,
        bedrooms: 2,
        furnishing: "Fully Furnished",
        amenities: ["WiFi", "Pool"],
        image: { url: "/images/placeholder.png" },
        images: [{ url: "/images/placeholder.png", category: "Living Room" }],
        allCategorizedImages: [{ url: "/images/placeholder.png", category: "Living Room" }],
        geometry: { type: "Point", coordinates: [73.8278, 15.4909] },
        owner: { _id: "507f1f77bcf86cd799439012", username: "hostuser" },
        reviews: [{ _id: "507f1f77bcf86cd799439013", rating: 5, comment: "Great!", author: null, createdAt: new Date() }]
    };

    const sharedLocals = {
        currUser: null,
        success: [],
        error: [],
        razorpayKeyId: "",
        isGoogleAuthEnabled: false,
        mapToken: "",
        reqQuery: {},
        layout: () => {}
    };

    const renderCheck = (relPath, extraLocals = {}) => {
        const fullPath = path.join(viewsDir, relPath);
        const content = fs.readFileSync(fullPath, "utf8");
        const html = ejs.render(content, { ...sharedLocals, ...extraLocals }, { filename: fullPath });
        assert.ok(html.length > 0);
    };

    renderCheck("listings/index.ejs", { allListings: [sampleListing] });
    renderCheck("listings/show.ejs", { listing: sampleListing });
    renderCheck("listings/new.ejs");
    renderCheck("listings/edit.ejs", { listing: sampleListing, originalImageUrl: "/images/placeholder.png" });
    renderCheck("listings/error.ejs", { message: "Not found", statusCode: 404 });
    renderCheck("reservations/new.ejs", { listing: sampleListing });
    renderCheck("reservations/index.ejs", { reservations: [] });
    renderCheck("reservations/success.ejs", { reservation: { _id: "r1", listing: null, checkIn: new Date(), checkOut: new Date(), numberOfGuests: 2, totalPrice: 5900 } });
    renderCheck("reservations/failed.ejs");
    renderCheck("users/login.ejs");
    renderCheck("users/signup.ejs");
    renderCheck("users/forgot-password.ejs");
    renderCheck("users/reset-password.ejs", { token: "abc123" });
    renderCheck("contact.ejs");
});

test("HTTP server smoke checks: health, root redirect, login, contact, auth gate, 404 JSON & HTML", async () => {
    const server = http.createServer(app);
    await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
    const { port } = server.address();
    const baseUrl = `http://127.0.0.1:${port}`;

    try {
        const health = await fetch(`${baseUrl}/health`);
        assert.equal(health.status, 200);
        const healthJson = await health.json();
        assert.equal(healthJson.status, "ok");

        const rootRes = await fetch(`${baseUrl}/`, { redirect: "manual" });
        assert.equal(rootRes.status, 302);
        assert.equal(rootRes.headers.get("location"), "/listings");

        const loginRes = await fetch(`${baseUrl}/login`);
        assert.equal(loginRes.status, 200);
        const loginHtml = await loginRes.text();
        assert.ok(loginHtml.includes("Welcome Back"));

        const contactRes = await fetch(`${baseUrl}/contact`);
        assert.equal(contactRes.status, 200);

        const placeholderRes = await fetch(`${baseUrl}/images/placeholder.png`);
        assert.equal(placeholderRes.status, 200);

        const logoRes = await fetch(`${baseUrl}/images/logo.png`);
        assert.equal(logoRes.status, 200);

        const protectedApi = await fetch(`${baseUrl}/reservations`, {
            method: "POST",
            headers: { "Content-Type": "application/json", "Accept": "application/json" },
            body: JSON.stringify({})
        });
        assert.equal(protectedApi.status, 401);
        const protJson = await protectedApi.json();
        assert.equal(protJson.success, false);

        const notFoundJson = await fetch(`${baseUrl}/api/nonexistent`, {
            headers: { "Accept": "application/json" }
        });
        assert.equal(notFoundJson.status, 404);
        const nfData = await notFoundJson.json();
        assert.equal(nfData.success, false);

        const notFoundHtml = await fetch(`${baseUrl}/does-not-exist`);
        assert.equal(notFoundHtml.status, 404);
    } finally {
        await new Promise((resolve) => server.close(resolve));
    }
});

test("Smart Match prioritizes active search criteria over saved preferences and avoids fake defaults", () => {
    const { buildSmartMatchContext, scoreListingsForSmartMatch } = require("../controllers/ai.js");
    const { buildListingFilterQuery } = require("../controllers/listings.js");

    const nyFlat = {
        _id: "ny1",
        title: "Manhattan Studio",
        location: "New York",
        country: "USA",
        price: 28000,
        category: 3,
        bedrooms: 2,
        amenities: ["WiFi", "Kitchen"]
    };
    const noidaFlat = {
        _id: "nd1",
        title: "Sector 62 Apartment",
        location: "Noida",
        country: "India",
        price: 12000,
        category: 3,
        bedrooms: 2,
        amenities: ["WiFi"]
    };
    const savedPrefs = { preferredLocation: "Noida", maxBudget: 15000 };

    // 1. Search "New York" overrides saved "Noida" preference
    const nyCtx = buildSmartMatchContext({ location: "New York" }, savedPrefs);
    assert.equal(nyCtx.hasActiveSearch, true);
    assert.equal(nyCtx.location, "New York");
    assert.equal(nyCtx.maxBudget, 15000); // uses saved budget only because search did not provide budget
    const nyFilter = buildListingFilterQuery({ location: "New York" });
    assert.ok(nyFilter.$and && nyFilter.$and.length === 1);
    const nyScored = scoreListingsForSmartMatch([nyFlat], nyCtx);
    assert.ok(nyScored[0].matchReasons.some(r => r.includes("New York")));
    assert.ok(!nyScored[0].matchReasons.some(r => r.includes("Noida")));

    // 2. Search "Noida" recommends Noida properties
    const noidaCtx = buildSmartMatchContext({ location: "Noida" }, {});
    assert.equal(noidaCtx.hasActiveSearch, true);
    assert.equal(noidaCtx.location, "Noida");
    const noidaScored = scoreListingsForSmartMatch([noidaFlat, nyFlat], noidaCtx);
    assert.equal(noidaScored[0].listing._id, "nd1");
    assert.ok(noidaScored[0].matchReasons.some(r => r.includes("Noida")));

    // 3. Search "New York" with ₹30,000 budget overrides both saved location & saved ₹15,000 budget
    const nyBudgetCtx = buildSmartMatchContext({ location: "New York", maxPrice: "30000" }, savedPrefs);
    assert.equal(nyBudgetCtx.location, "New York");
    assert.equal(nyBudgetCtx.maxBudget, 30000);
    const nyBudgetScored = scoreListingsForSmartMatch([nyFlat], nyBudgetCtx);
    assert.equal(nyBudgetScored[0].score, 100);
    assert.ok(nyBudgetScored[0].matchReasons.some(r => r.includes("30,000")));
    assert.ok(nyBudgetScored[0].matchReasons.some(r => r.includes("New York")));
    assert.ok(!nyBudgetScored[0].matchReasons.some(r => r.includes("Noida")));

    // 4a. Clear filters with saved preferences falls back to saved preferences
    const clearedWithPrefs = buildSmartMatchContext({}, savedPrefs);
    assert.equal(clearedWithPrefs.hasActiveSearch, false);
    assert.equal(clearedWithPrefs.location, "Noida");
    assert.equal(clearedWithPrefs.maxBudget, 15000);

    // 4b. Clear filters with NO saved preferences does NOT invent Noida or ₹25,000
    const clearedNoPrefs = buildSmartMatchContext({}, {});
    assert.equal(clearedNoPrefs.hasActiveSearch, false);
    assert.equal(clearedNoPrefs.location, null);
    assert.equal(clearedNoPrefs.maxBudget, null);
    const emptyScored = scoreListingsForSmartMatch([nyFlat], clearedNoPrefs);
    assert.ok(!emptyScored[0].matchReasons.some(r => r.includes("Noida")));
});

test("Password reset email includes registered username alongside reset link", () => {
    const { buildResetEmailText } = require("../controllers/users.js");
    const emailBody = buildResetEmailText({
        username: "Ayush_Katiyar_6013",
        resetUrl: "https://stayease-flame.vercel.app/reset-password/token123"
    });
    assert.ok(emailBody.includes("Ayush_Katiyar_6013"));
    assert.ok(emailBody.includes("https://stayease-flame.vercel.app/reset-password/token123"));

    const withoutUser = buildResetEmailText({
        username: "",
        resetUrl: "https://stayease-flame.vercel.app/reset-password/token123"
    });
    assert.ok(!withoutUser.includes("Your StayEase username"));
    assert.ok(withoutUser.includes("https://stayease-flame.vercel.app/reset-password/token123"));
});
