const express = require("express");
const router = express.Router();
const wrapAsync = require("../utils/wrapAsync.js");
const { isLoggedIn } = require("../utils/middleware.js");
const { createRateLimiter } = require("../utils/rateLimiter.js");
const {
    generateListing,
    parseSearch,
    propertyChat,
    checkListing,
    compareProperties,
    getRecommendations,
    enhanceReviewController,
    summarizeReviewsController,
    scanFinePrintController,
    neighborhoodInsightsController
} = require("../controllers/ai.js");

const aiLimiter = createRateLimiter({
    windowMs: 15 * 60 * 1000,
    max: 60,
    message: "Too many AI requests. Please wait a moment before trying again."
});

router.use(aiLimiter);

// POST /api/ai/generate-listing - Generate listing details from natural prompt (Auth required)
router.post("/generate-listing", isLoggedIn, wrapAsync(generateListing));

// POST /api/ai/parse-search - Parse natural language property query (Public)
router.post("/parse-search", wrapAsync(parseSearch));

// POST /api/ai/property-chat - Answer question about specific property (Public/Tenant)
router.post("/property-chat", wrapAsync(propertyChat));

// POST /api/ai/check-listing - Evaluate listing completeness & return suggestions
router.post("/check-listing", isLoggedIn, wrapAsync(checkListing));

// POST /api/ai/compare-properties - Compare properties & generate factual trade-off summary
router.post("/compare-properties", wrapAsync(compareProperties));

// GET /api/ai/recommendations - Personalized property recommendations
router.get("/recommendations", wrapAsync(getRecommendations));

// POST /api/ai/enhance-review - AI Review Writing Assistant
router.post("/enhance-review", wrapAsync(enhanceReviewController));

// POST /api/ai/summarize-reviews - AI Review Insights & Sentiment Summary
router.post("/summarize-reviews", wrapAsync(summarizeReviewsController));

// POST /api/ai/scan-fine-print - AI Red Flag & Fine Print Scanner
router.post("/scan-fine-print", wrapAsync(scanFinePrintController));

// POST /api/ai/neighborhood-insights - AI Neighborhood Vibe & Location Insights
router.post("/neighborhood-insights", wrapAsync(neighborhoodInsightsController));

module.exports = router;
