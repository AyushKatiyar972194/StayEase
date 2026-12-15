const mongoose = require("mongoose");
const Listing = require("./models/listing.js");
const ExpressError = require("./utils/ExpressError.js");
const { listingSchema, reviewSchema } = require("./schema.js");
const Review = require("./models/review.js");
const { wantsJson, sanitizeRedirectUrl } = require("./utils/helpers.js");

module.exports.isLoggedIn = (req, res, next) => {
    if (!req.isAuthenticated() || !req.user) {
        if (wantsJson(req)) {
            return res.status(401).json({
                success: false,
                error: !req.isAuthenticated() ? "Authentication required" : "User session expired"
            });
        }
        if (req.method === "GET") {
            req.session.redirectUrl = sanitizeRedirectUrl(req.originalUrl, "/listings");
        }
        req.flash("error", "You must be logged in to StayEase!");
        return res.redirect("/login");
    }
    return next();
};

module.exports.saveRedirectUrl = (req, res, next) => {
    if (req.session && req.session.redirectUrl) {
        res.locals.redirectUrl = sanitizeRedirectUrl(req.session.redirectUrl, "/listings");
    }
    return next();
};

module.exports.isOwner = async (req, res, next) => {
    try {
        const { id } = req.params;
        if (!mongoose.Types.ObjectId.isValid(id)) {
            if (wantsJson(req)) {
                return res.status(404).json({ success: false, error: "Listing not found" });
            }
            req.flash("error", "Listing not found");
            return res.redirect("/listings");
        }

        const listing = await Listing.findById(id).populate("owner");
        if (!listing) {
            if (wantsJson(req)) {
                return res.status(404).json({ success: false, error: "Listing not found" });
            }
            req.flash("error", "Listing not found");
            return res.redirect("/listings");
        }

        const currentUserId = req.user?._id ? req.user._id.toString() : null;
        if (!currentUserId) {
            if (wantsJson(req)) {
                return res.status(401).json({ success: false, error: "Authentication required" });
            }
            req.flash("error", "You must be logged in to perform this action");
            return res.redirect("/login");
        }

        const ownerId = listing.owner?._id?.toString();
        if (!ownerId || ownerId !== currentUserId) {
            if (wantsJson(req)) {
                return res.status(403).json({
                    success: false,
                    error: "You don't have permission to perform this action"
                });
            }
            req.flash("error", "You don't have permission to perform this action");
            return res.redirect(`/listings/${id}`);
        }

        return next();
    } catch (error) {
        console.error("Error in isOwner middleware:", error);
        if (wantsJson(req)) {
            return res.status(500).json({
                success: false,
                error: "An error occurred while checking ownership"
            });
        }
        req.flash("error", "An error occurred while checking ownership");
        return res.redirect("/listings");
    }
};

module.exports.validateListing = (req, res, next) => {
    const { error } = listingSchema.validate(req.body);
    if (error) {
        const errMsg = error.details.map((el) => el.message).join(",");
        return next(new ExpressError(400, errMsg));
    }
    return next();
};

module.exports.validateReview = (req, res, next) => {
    const { error } = reviewSchema.validate(req.body);
    if (error) {
        const errMsg = error.details.map((el) => el.message).join(",");
        return next(new ExpressError(400, errMsg));
    }
    return next();
};

module.exports.isReviewAuthor = async (req, res, next) => {
    try {
        const { id, reviewId } = req.params;
        if (!mongoose.Types.ObjectId.isValid(reviewId)) {
            if (wantsJson(req)) {
                return res.status(404).json({ success: false, error: "Review not found" });
            }
            req.flash("error", "Review not found");
            return res.redirect(`/listings/${id}`);
        }

        const review = await Review.findById(reviewId);
        if (!review) {
            if (wantsJson(req)) {
                return res.status(404).json({ success: false, error: "Review not found" });
            }
            req.flash("error", "Review not found");
            return res.redirect(`/listings/${id}`);
        }

        const currentUserId = req.user?._id || res.locals.currUser?._id;
        if (!currentUserId || !review.author || !review.author.equals(currentUserId)) {
            if (wantsJson(req)) {
                return res.status(403).json({
                    success: false,
                    error: "You are not the author of this review"
                });
            }
            req.flash("error", "You are not the author of this review");
            return res.redirect(`/listings/${id}`);
        }

        return next();
    } catch (error) {
        return next(error);
    }
};