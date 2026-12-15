const express = require("express");
const router = express.Router();
const wrapAsync = require("../utils/wrapAsync.js");
const { isLoggedIn, isOwner, validateListing } = require("../utils/middleware.js");
const {
  index,
  renderNewForm,
  showListings,
  createListings,
  renderEditForm,
  updateListings,
  deleteListings,
  filter,
  search,
  aiSearch
} = require("../controllers/listings.js");
const multer = require("multer");
const { storage, MAX_FILE_SIZE } = require("../cloudConfig.js");
const ExpressError = require("../utils/ExpressError.js");

const upload = multer({
  storage,
  limits: {
    fileSize: MAX_FILE_SIZE
  },
  fileFilter: (req, file, cb) => {
    if (file.mimetype && file.mimetype.startsWith("image/")) {
      cb(null, true);
    } else {
      cb(new ExpressError(400, "Only image files (PNG, JPG, JPEG, WebP) are allowed."));
    }
  }
});

// AI Search route
router.get("/ai-search", wrapAsync(aiSearch));

// Search route
router.get("/search", wrapAsync(search));

// Filter route
router.get("/filter/:id", wrapAsync(filter));

// New route must come before /:id routes
router.get("/new", isLoggedIn, renderNewForm);

// Index and Create routes
router.route("/")
  .get(wrapAsync(index))
  .post(
    isLoggedIn,
    upload.fields([{ name: "listing[image]", maxCount: 1 }, { name: "listing[images]", maxCount: 10 }]),
    validateListing,
    wrapAsync(createListings)
  );

// Edit route
router.get("/:id/edit", isLoggedIn, isOwner, wrapAsync(renderEditForm));

// Show, Update, and Delete routes
router.route("/:id")
  .get(wrapAsync(showListings))
  .put(
    isLoggedIn,
    isOwner,
    upload.fields([{ name: "listing[image]", maxCount: 1 }, { name: "listing[images]", maxCount: 10 }]),
    validateListing,
    wrapAsync(updateListings)
  )
  .delete(isLoggedIn, isOwner, wrapAsync(deleteListings));

module.exports = router;
