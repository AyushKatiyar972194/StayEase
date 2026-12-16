const mongoose = require("mongoose");
const { escapeRegex, normalizeStringList } = require("../utils/helpers.js");
const { buildListingFilterQuery, buildCategoryCondition } = require("./listings.js");
const { generateListingFromPrompt } = require("../services/aiService.js");

async function generateListing(req, res) {
    try {
        const { prompt } = req.body;

        if (!prompt || typeof prompt !== "string" || !prompt.trim()) {
            return res.status(400).json({
                success: false,
                message: "Property description prompt is required."
            });
        }

        const result = await generateListingFromPrompt(prompt.trim());

        if (!result.success) {
            return res.status(500).json({
                success: false,
                message: result.message || "AI assistance is temporarily unavailable."
            });
        }

        return res.json({
            success: true,
            data: result.data
        });
    } catch (error) {
        console.error("Error in aiController.generateListing:", error);
        return res.status(500).json({
            success: false,
            message: "An unexpected error occurred while processing AI request."
        });
    }
}

async function parseSearch(req, res) {
    try {
        const { query } = req.body;

        if (!query || typeof query !== "string" || !query.trim()) {
            return res.status(400).json({
                success: false,
                message: "Search query is required."
            });
        }

        const { parseNaturalSearch } = require("../services/aiService.js");
        const result = await parseNaturalSearch(query.trim());

        if (!result.success) {
            return res.status(500).json({
                success: false,
                message: result.message || "AI search parsing is temporarily unavailable."
            });
        }

        return res.json({
            success: true,
            data: result.data
        });
    } catch (error) {
        console.error("Error in aiController.parseSearch:", error);
        return res.status(500).json({
            success: false,
            message: "An unexpected error occurred while parsing search query."
        });
    }
}

async function propertyChat(req, res) {
    try {
        const { listingId, question } = req.body;

        if (!listingId || !question || typeof question !== "string" || !question.trim()) {
            return res.status(400).json({
                success: false,
                message: "Listing ID and question are required."
            });
        }

        if (!mongoose.Types.ObjectId.isValid(listingId)) {
            return res.status(400).json({
                success: false,
                message: "Invalid listing ID."
            });
        }

        const Listing = require("../models/listing.js");
        const listing = await Listing.findById(listingId).populate({
            path: "reviews",
            select: "rating comment"
        });

        if (!listing) {
            return res.status(404).json({
                success: false,
                message: "Target property listing not found."
            });
        }

        const { answerPropertyQuery } = require("../services/aiService.js");
        const result = await answerPropertyQuery(listing, question.trim());

        if (!result.success) {
            return res.status(500).json({
                success: false,
                message: result.message || "AI assistant is temporarily unavailable."
            });
        }

        return res.json({
            success: true,
            answer: result.answer
        });
    } catch (error) {
        console.error("Error in aiController.propertyChat:", error);
        return res.status(500).json({
            success: false,
            message: "An unexpected error occurred while processing your property question."
        });
    }
}

async function checkListing(req, res) {
    try {
        const rawData = req.body.listing || req.body || {};
        const listingData = {
            ...rawData,
            amenities: normalizeStringList(rawData.amenities)
        };
        const { evaluateListingQuality } = require("../services/aiService.js");

        const result = evaluateListingQuality(listingData);

        return res.json({
            success: true,
            qualityScore: result.score,
            tips: result.tips
        });
    } catch (error) {
        console.error("Error in aiController.checkListing:", error);
        return res.status(500).json({
            success: false,
            message: "An error occurred while evaluating listing quality."
        });
    }
}

async function compareProperties(req, res) {
    try {
        const { propertyIds } = req.body;

        if (!Array.isArray(propertyIds) || propertyIds.length < 2 || propertyIds.length > 4) {
            return res.status(400).json({
                success: false,
                message: "Please select between 2 and 4 properties to compare."
            });
        }

        const validIds = propertyIds.filter((id) => mongoose.Types.ObjectId.isValid(id));
        if (validIds.length < 2) {
            return res.status(400).json({
                success: false,
                message: "Please select at least 2 valid properties to compare."
            });
        }

        const Listing = require("../models/listing.js");
        const properties = await Listing.find({ _id: { $in: validIds } });

        if (!properties || properties.length < 2) {
            return res.status(404).json({
                success: false,
                message: "Selected properties could not be loaded."
            });
        }

        const { compareListingsSummary } = require("../services/aiService.js");
        const aiResult = await compareListingsSummary(properties);

        return res.json({
            success: true,
            properties,
            summary: aiResult.summary
        });
    } catch (error) {
        console.error("Error in aiController.compareProperties:", error);
        return res.status(500).json({
            success: false,
            message: "An error occurred while comparing properties."
        });
    }
}

function buildSmartMatchContext(queryParams = {}, userPrefs = {}) {
    const cleanStr = (v) => (typeof v === "string" && v.trim() ? v.trim() : null);
    const cleanNum = (v) => (v !== undefined && v !== null && v !== "" && !isNaN(Number(v)) ? Math.max(0, Number(v)) : null);

    const searchLocation = cleanStr(queryParams.location);
    let searchMinPrice = cleanNum(queryParams.minPrice);
    let searchMaxPrice = cleanNum(queryParams.maxPrice);
    if (searchMinPrice !== null && searchMaxPrice !== null && searchMinPrice > searchMaxPrice) {
        [searchMinPrice, searchMaxPrice] = [searchMaxPrice, searchMinPrice];
    }
    const searchCategory = queryParams.category !== undefined && queryParams.category !== null && String(queryParams.category).trim()
        ? String(queryParams.category).trim()
        : null;
    const searchBedrooms = cleanNum(queryParams.bedrooms);
    const searchFurnishing = cleanStr(queryParams.furnishing);
    const searchAmenities = normalizeStringList(queryParams.amenities);
    const searchKeywords = cleanStr(queryParams.keywords);

    const hasActiveSearch = Boolean(
        searchLocation ||
        searchMinPrice !== null ||
        searchMaxPrice !== null ||
        searchCategory ||
        searchBedrooms !== null ||
        searchFurnishing ||
        searchAmenities.length > 0 ||
        searchKeywords
    );

    const savedLocation = cleanStr(userPrefs.preferredLocation);
    const savedMaxBudget = cleanNum(userPrefs.maxBudget);
    const savedCategory = userPrefs.category !== undefined && userPrefs.category !== null && String(userPrefs.category).trim()
        ? String(userPrefs.category).trim()
        : null;
    const savedBedrooms = cleanNum(userPrefs.bedrooms);
    const savedFurnishing = cleanStr(userPrefs.furnishing);
    const savedAmenities = normalizeStringList(userPrefs.amenities);

    return {
        hasActiveSearch,
        location: searchLocation || savedLocation || null,
        minBudget: searchMinPrice,
        maxBudget: searchMaxPrice !== null ? searchMaxPrice : savedMaxBudget,
        category: searchCategory || savedCategory || null,
        bedrooms: searchBedrooms !== null ? searchBedrooms : savedBedrooms,
        furnishing: searchFurnishing || savedFurnishing || null,
        amenities: searchAmenities.length > 0 ? searchAmenities : savedAmenities,
        keywords: searchKeywords
    };
}

function listingMatchesCategory(listing, targetCategory) {
    if (!targetCategory) return Boolean(listing.category);
    const catNum = Number(targetCategory);
    if (!isNaN(catNum)) {
        if (Number(listing.category) === catNum) return true;
        const cond = buildCategoryCondition(catNum);
        if (cond && Array.isArray(cond.$or)) {
            return cond.$or.some((clause) => {
                if (clause.category !== undefined && String(listing.category) === String(clause.category)) return true;
                if (clause.title instanceof RegExp && listing.title && clause.title.test(listing.title)) return true;
                if (clause.description instanceof RegExp && listing.description && clause.description.test(listing.description)) return true;
                return false;
            });
        }
        return false;
    }
    const reg = new RegExp(escapeRegex(String(targetCategory)), "i");
    return Boolean(
        (listing.category && reg.test(String(listing.category))) ||
        (listing.title && reg.test(listing.title)) ||
        (listing.description && reg.test(listing.description))
    );
}

function scoreListingsForSmartMatch(listings, context) {
    return listings.map((listing) => {
        let score = 0;
        const matchReasons = [];

        if (context.maxBudget !== null) {
            if (listing.price && listing.price <= context.maxBudget) {
                score += 30;
                matchReasons.push(`Under ₹${context.maxBudget.toLocaleString("en-IN")} budget`);
            } else if (listing.price) {
                score += Math.max(0, 30 - Math.floor((listing.price - context.maxBudget) / 1000));
            }
        } else if (listing.price) {
            score += 15;
        }

        if (context.location) {
            const locReg = new RegExp(escapeRegex(context.location), "i");
            const matchesLoc = Boolean(
                (listing.location && locReg.test(listing.location)) ||
                (listing.title && locReg.test(listing.title)) ||
                (listing.country && locReg.test(listing.country)) ||
                (listing.description && locReg.test(listing.description))
            );
            if (matchesLoc) {
                score += 25;
                matchReasons.push(`Matches ${context.location} (${listing.location || listing.country || context.location})`);
            } else if (listing.location) {
                score += 5;
            }
        } else if (listing.location) {
            score += 15;
        }

        if (context.category) {
            if (listingMatchesCategory(listing, context.category)) {
                score += 15;
                matchReasons.push("Matches selected home type");
            }
        } else if (listing.category) {
            score += 15;
        }

        if (context.bedrooms !== null) {
            const matchesRooms = listing.bedrooms !== undefined && listing.bedrooms !== null && (
                context.bedrooms >= 3 ? listing.bedrooms >= context.bedrooms : listing.bedrooms === context.bedrooms
            );
            if (matchesRooms) {
                score += 15;
                matchReasons.push(`${listing.bedrooms} BHK configuration`);
            }
        } else if (listing.bedrooms !== undefined && listing.bedrooms !== null) {
            score += 15;
            matchReasons.push(`${listing.bedrooms} BHK configuration`);
        }

        if (context.amenities && context.amenities.length > 0) {
            const listingAmenities = Array.isArray(listing.amenities) ? listing.amenities : [];
            const matched = listingAmenities.filter((la) =>
                context.amenities.some((ca) => new RegExp(escapeRegex(ca), "i").test(la))
            );
            if (matched.length > 0) {
                score += 15;
                matchReasons.push(`Includes amenities (${matched.slice(0, 2).join(", ")})`);
            }
        } else if (Array.isArray(listing.amenities) && listing.amenities.length > 0) {
            score += 15;
            matchReasons.push(`Includes amenities (${listing.amenities.slice(0, 2).join(", ")})`);
        }

        if (matchReasons.length === 0 && listing.location) {
            matchReasons.push(`Located in ${listing.location}`);
        }

        return { listing, score, matchReasons };
    }).sort((a, b) => b.score - a.score);
}

async function getRecommendations(req, res) {
    try {
        if (mongoose.connection.readyState !== 1) {
            return res.json({ success: true, recommendations: [] });
        }

        const Listing = require("../models/listing.js");
        const { generateRecommendationExplanation } = require("../services/aiService.js");

        const queryParams = req.query || {};
        const userPref = req.user?.preferences || {};
        const context = buildSmartMatchContext(queryParams, userPref);

        let mongoFilter = {};
        if (context.hasActiveSearch) {
            mongoFilter = buildListingFilterQuery(queryParams);
        }

        const candidateListings = await Listing.find(mongoFilter).limit(20);

        if (!candidateListings || candidateListings.length === 0) {
            return res.json({ success: true, recommendations: [] });
        }

        const scoredListings = scoreListingsForSmartMatch(candidateListings, context);
        const top3 = scoredListings.slice(0, 3);

        const recommendations = await Promise.all(
            top3.map(async (item) => {
                const explanation = await generateRecommendationExplanation(item.matchReasons, item.listing.title);
                return {
                    listing: item.listing,
                    matchScore: Math.min(100, item.score),
                    matchReasons: item.matchReasons,
                    explanation
                };
            })
        );

        return res.json({
            success: true,
            recommendations
        });
    } catch (error) {
        console.error("Error in aiController.getRecommendations:", error);
        return res.status(500).json({
            success: false,
            message: "An error occurred while building recommendations."
        });
    }
}

async function enhanceReviewController(req, res) {
    try {
        const { notes, rating } = req.body;
        if (!notes || typeof notes !== "string" || !notes.trim()) {
            return res.status(400).json({
                success: false,
                message: "Review notes are required."
            });
        }

        const { enhanceReview } = require("../services/aiService.js");
        const result = await enhanceReview(notes.trim(), rating || 5);

        return res.json({
            success: result.success,
            enhancedComment: result.enhancedComment,
            message: result.message
        });
    } catch (error) {
        console.error("Error in aiController.enhanceReviewController:", error);
        return res.status(500).json({
            success: false,
            message: "An error occurred while enhancing review."
        });
    }
}

async function summarizeReviewsController(req, res) {
    try {
        const { listingId } = req.body;
        if (!listingId) {
            return res.status(400).json({
                success: false,
                message: "Listing ID is required."
            });
        }

        if (!mongoose.Types.ObjectId.isValid(listingId)) {
            return res.status(400).json({
                success: false,
                message: "Invalid listing ID."
            });
        }

        const Listing = require("../models/listing.js");
        const listing = await Listing.findById(listingId).populate({
            path: "reviews",
            select: "rating comment"
        });

        if (!listing || !listing.reviews || listing.reviews.length === 0) {
            return res.json({
                success: true,
                summary: "No guest reviews submitted yet for this property."
            });
        }

        const { summarizeReviews } = require("../services/aiService.js");
        const result = await summarizeReviews(listing.reviews);

        return res.json({
            success: true,
            summary: result.summary
        });
    } catch (error) {
        console.error("Error in aiController.summarizeReviewsController:", error);
        return res.status(500).json({
            success: false,
            message: "An error occurred while summarizing reviews."
        });
    }
}

async function scanFinePrintController(req, res) {
    try {
        const { listingId } = req.body;
        if (!listingId) {
            return res.status(400).json({ success: false, message: "Listing ID is required." });
        }
        if (!mongoose.Types.ObjectId.isValid(listingId)) {
            return res.status(400).json({ success: false, message: "Invalid listing ID." });
        }

        const Listing = require("../models/listing.js");
        const listing = await Listing.findById(listingId);
        if (!listing) {
            return res.status(404).json({ success: false, message: "Listing not found." });
        }
        const { scanListingFinePrint } = require("../services/aiService.js");
        const result = await scanListingFinePrint(listing);
        return res.json({ success: true, alerts: result.alerts });
    } catch (error) {
        console.error("Error in scanFinePrintController:", error);
        return res.status(500).json({ success: false, message: "Error scanning fine print." });
    }
}

async function neighborhoodInsightsController(req, res) {
    try {
        const { location } = req.body;
        const { getNeighborhoodInsights } = require("../services/aiService.js");
        const result = await getNeighborhoodInsights(location || "India");
        return res.json({ success: true, insights: result.insights });
    } catch (error) {
        console.error("Error in neighborhoodInsightsController:", error);
        return res.status(500).json({ success: false, message: "Error generating neighborhood insights." });
    }
}

module.exports = {
    generateListing,
    parseSearch,
    propertyChat,
    checkListing,
    compareProperties,
    getRecommendations,
    buildSmartMatchContext,
    scoreListingsForSmartMatch,
    enhanceReviewController,
    summarizeReviewsController,
    scanFinePrintController,
    neighborhoodInsightsController
};
