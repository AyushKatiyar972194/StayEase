const express = require("express");
const router = express.Router({ mergeParams: true });
const wrapAsync = require("../utils/wrapAsync.js");
const {
  validateReview,
  isLoggedIn,
  isReviewAuthor,
} = require("../utils/middleware.js");

const { createReview, deleteReview } = require("../controllers/reviews.js");

// Post Review Route (authenticate before validating body)
router.post(
  "/",
  isLoggedIn,
  validateReview,
  wrapAsync(createReview)
);

// Delete Review Route
router.delete(
  "/:reviewId",
  isLoggedIn,
  isReviewAuthor,
  wrapAsync(deleteReview)
);

module.exports = router;
