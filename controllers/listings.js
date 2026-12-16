const mongoose = require("mongoose");
const Listing = require("../models/listing.js");
const mbxGeocoding = require("@mapbox/mapbox-sdk/services/geocoding");
const { escapeRegex, wantsJson, normalizeStringList } = require("../utils/helpers.js");

const DEFAULT_COORDINATES = [77.2090, 28.6139];

function getGeocodingClient() {
  const token = process.env.MAP_TOKEN;
  if (!token || !token.trim()) {
    return null;
  }
  return mbxGeocoding({ accessToken: token.trim() });
}

async function geocodeLocation(locationQuery, fallbackCoords = DEFAULT_COORDINATES) {
  try {
    const client = getGeocodingClient();
    if (!client || !locationQuery || !locationQuery.trim()) {
      return { type: "Point", coordinates: fallbackCoords };
    }
    const response = await client
      .forwardGeocode({
        query: locationQuery.trim(),
        limit: 1,
      })
      .send();

    const coords = response?.body?.features?.[0]?.geometry?.coordinates;
    if (Array.isArray(coords) && coords.length === 2) {
      return { type: "Point", coordinates: coords };
    }
  } catch (geoErr) {
    console.warn("Geocoding failed, using fallback coordinates:", geoErr.message);
  }
  return { type: "Point", coordinates: fallbackCoords };
}

const CATEGORY_MAP_TEXT = {
  1: ["trending", "1"],
  2: ["house", "home", "2"],
  3: ["apartment", "flat", "3"],
  4: ["cabin", "4"],
  5: ["castle", "5"],
  6: ["villa", "6"],
  7: ["beach", "beachfront", "7"],
  8: ["swimming", "pool", "8"],
  9: ["mountains", "mountain", "9"],
  10: ["hostel", "pg", "10"],
  11: ["farmhouse", "farm", "11"],
  12: ["treehouse", "12"],
  14: ["city center", "citycenter", "city", "downtown", "14"],
  15: ["countryside", "country", "15"],
  16: ["lakefront", "lake", "16"],
  17: ["pet friendly", "pet", "dog", "17"],
  18: ["family", "kids", "18"],
  19: ["budget", "19"],
  20: ["luxury", "20"],
  21: ["unique", "21"],
  22: ["camping", "camp", "22"],
  23: ["skiing", "ski", "23"],
  24: ["golf", "24"],
  25: ["spa", "25"],
  26: ["business", "26"]
};

function buildCategoryCondition(category) {
  if (!category && category !== 0) return null;
  const catStr = String(category).trim();
  if (!catStr) return null;

  const catNum = Number(catStr);
  const catOrConds = [];

  if (!isNaN(catNum)) {
    catOrConds.push({ category: catNum });
    catOrConds.push({ category: String(catNum) });
    const keywords = CATEGORY_MAP_TEXT[catNum] || [];
    keywords.forEach((kw) => {
      const reg = new RegExp(escapeRegex(kw), "i");
      catOrConds.push({ title: reg });
      catOrConds.push({ description: reg });
    });
  } else {
    const catReg = new RegExp(escapeRegex(catStr), "i");
    catOrConds.push({ category: catReg });
    catOrConds.push({ title: catReg });
    catOrConds.push({ description: catReg });
  }

  return catOrConds.length > 0 ? { $or: catOrConds } : null;
}

function buildListingFilterQuery(queryParams = {}) {
  const { location, minPrice, maxPrice, bedrooms, furnishing, category, amenities } = queryParams;
  const conditions = [];

  if (typeof location === "string" && location.trim()) {
    const locRegex = new RegExp(escapeRegex(location.trim()), "i");
    conditions.push({
      $or: [
        { location: locRegex },
        { title: locRegex },
        { country: locRegex },
        { description: locRegex }
      ]
    });
  }

  let minVal = minPrice !== undefined && minPrice !== "" && !isNaN(Number(minPrice)) ? Math.max(0, Number(minPrice)) : null;
  let maxVal = maxPrice !== undefined && maxPrice !== "" && !isNaN(Number(maxPrice)) ? Math.max(0, Number(maxPrice)) : null;
  if (minVal !== null && maxVal !== null && minVal > maxVal) {
    [minVal, maxVal] = [maxVal, minVal];
  }

  const priceCond = {};
  if (minVal !== null) priceCond.$gte = minVal;
  if (maxVal !== null) priceCond.$lte = maxVal;
  if (Object.keys(priceCond).length > 0) {
    conditions.push({ price: priceCond });
  }

  if (bedrooms !== undefined && bedrooms !== "" && !isNaN(Number(bedrooms))) {
    const bhk = Number(bedrooms);
    if (bhk >= 3) {
      conditions.push({ bedrooms: { $gte: bhk } });
    } else if (bhk >= 0) {
      conditions.push({ bedrooms: bhk });
    }
  }

  if (typeof furnishing === "string" && furnishing.trim()) {
    conditions.push({ furnishing: new RegExp(`^${escapeRegex(furnishing.trim())}$`, "i") });
  }

  const catCond = buildCategoryCondition(category);
  if (catCond) {
    conditions.push(catCond);
  }

  const amList = normalizeStringList(amenities);
  if (amList.length > 0) {
    const amRegexes = amList.map((a) => new RegExp(escapeRegex(a), "i"));
    conditions.push({ amenities: { $in: amRegexes } });
  }

  return conditions.length > 0 ? { $and: conditions } : {};
}

async function index(req, res) {
  try {
    if (mongoose.connection.readyState !== 1) {
      return res.render("listings/index.ejs", {
        allListings: [],
        reqQuery: req.query || {},
        dbUnavailable: true
      });
    }

    const { sort } = req.query;
    const filterQuery = buildListingFilterQuery(req.query);
    let queryExec = Listing.find(filterQuery);

    if (sort === "price_asc") {
      queryExec = queryExec.sort({ price: 1 });
    } else if (sort === "price_desc") {
      queryExec = queryExec.sort({ price: -1 });
    } else if (sort === "newest") {
      queryExec = queryExec.sort({ _id: -1 });
    }

    const allListings = await queryExec;

    res.render("listings/index.ejs", { allListings, reqQuery: req.query || {} });
  } catch (err) {
    console.error("Error loading listings:", err);
    res.status(503).render("listings/index.ejs", {
      allListings: [],
      reqQuery: req.query || {},
      dbUnavailable: true
    });
  }
}

function renderNewForm(req, res) {
  res.render("listings/new.ejs");
}

async function showListings(req, res) {
  try {
    const { id } = req.params;
    if (!mongoose.Types.ObjectId.isValid(id)) {
      req.flash("error", "Property listing you requested does not exist!");
      return res.redirect("/listings");
    }

    const listing = await Listing.findById(id)
      .populate({
        path: "reviews",
        populate: {
          path: "author",
        },
      })
      .populate("owner");

    if (!listing) {
      req.flash("error", "Property listing you requested does not exist!");
      return res.redirect("/listings");
    }

    const mapToken = process.env.MAP_TOKEN || "";

    if (!listing.geometry || !Array.isArray(listing.geometry.coordinates) || listing.geometry.coordinates.length !== 2) {
      listing.geometry = {
        type: "Point",
        coordinates: [80.9462, 26.8467],
      };
    }

    res.render("listings/show.ejs", { listing, mapToken });
  } catch (error) {
    console.error("Error showing listing:", error);
    req.flash("error", "Error loading property listing");
    res.redirect("/listings");
  }
}

async function createListings(req, res) {
  try {
    const listingPayload = { ...req.body.listing };
    listingPayload.amenities = normalizeStringList(listingPayload.amenities);
    listingPayload.highlights = normalizeStringList(listingPayload.highlights);

    const newListing = new Listing(listingPayload);
    newListing.owner = req.user._id;
    newListing.images = [];

    const singleImageFile = req.file || (req.files && req.files["listing[image]"] ? req.files["listing[image]"][0] : null);
    const multiImageFiles = req.files && req.files["listing[images]"] ? req.files["listing[images]"] : [];

    let categories = req.body.listing?.imageCategories || [];
    if (!Array.isArray(categories)) {
      categories = [categories];
    }

    if (singleImageFile) {
      newListing.image = { url: singleImageFile.path, filename: singleImageFile.filename };
      newListing.images.push({
        url: singleImageFile.path,
        filename: singleImageFile.filename,
        category: "Main Cover",
      });
    }

    if (multiImageFiles && multiImageFiles.length > 0) {
      multiImageFiles.forEach((file, index) => {
        const cat = categories[index] || "Living Room";
        newListing.images.push({
          url: file.path,
          filename: file.filename,
          category: cat,
        });
      });
    }

    if ((!newListing.image || !newListing.image.url) && newListing.images.length > 0) {
      newListing.image = { url: newListing.images[0].url, filename: newListing.images[0].filename };
    }

    if (!newListing.image || !newListing.image.url) {
      newListing.image = {
        url: "https://images.unsplash.com/photo-1560518883-ce09059eeffa?ixlib=rb-4.0.3&auto=format&fit=crop&w=1080&q=80",
        filename: "default_property",
      };
      newListing.images.push({
        url: newListing.image.url,
        filename: newListing.image.filename,
        category: "Living Room",
      });
    }

    newListing.geometry = await geocodeLocation(req.body.listing.location || "India");

    await newListing.save();
    req.flash("success", "New Property Listed Successfully!");
    res.redirect("/listings");
  } catch (err) {
    console.error("Error creating listing:", err);
    req.flash("error", err.message || "Error creating listing");
    res.redirect("/listings/new");
  }
}

async function renderEditForm(req, res) {
  const { id } = req.params;
  if (!mongoose.Types.ObjectId.isValid(id)) {
    req.flash("error", "Listing you requested does not exist!");
    return res.redirect("/listings");
  }

  const listing = await Listing.findById(id);
  if (!listing) {
    req.flash("error", "Listing you requested does not exist!");
    return res.redirect("/listings");
  }

  let originalImageUrl = listing.image?.url || "/images/placeholder.png";
  if (originalImageUrl.includes("/upload")) {
    originalImageUrl = originalImageUrl.replace("/upload", "/upload/w_250");
  }
  res.render("listings/edit.ejs", { listing, originalImageUrl });
}

async function updateListings(req, res) {
  const { id } = req.params;
  try {
    if (!mongoose.Types.ObjectId.isValid(id)) {
      req.flash("error", "Listing not found");
      return res.redirect("/listings");
    }

    const listing = await Listing.findById(id);
    if (!listing) {
      req.flash("error", "Listing not found");
      return res.redirect("/listings");
    }

    const previousLocation = (listing.location || "").trim().toLowerCase();
    const updateData = { ...req.body.listing };
    delete updateData.owner;

    if (updateData.amenities !== undefined) {
      updateData.amenities = normalizeStringList(updateData.amenities);
    }
    if (updateData.highlights !== undefined) {
      updateData.highlights = normalizeStringList(updateData.highlights);
    }
    if (updateData.bedrooms === "") {
      updateData.bedrooms = undefined;
    }

    Object.assign(listing, updateData);

    const newLocation = (listing.location || "").trim().toLowerCase();
    const hasValidGeometry = listing.geometry && Array.isArray(listing.geometry.coordinates) && listing.geometry.coordinates.length === 2;
    if ((newLocation && newLocation !== previousLocation) || !hasValidGeometry) {
      listing.geometry = await geocodeLocation(listing.location || "India", hasValidGeometry ? listing.geometry.coordinates : DEFAULT_COORDINATES);
    }

    const singleImageFile = req.file || (req.files && req.files["listing[image]"] ? req.files["listing[image]"][0] : null);
    const multiImageFiles = req.files && req.files["listing[images]"] ? req.files["listing[images]"] : [];

    let categories = req.body.listing?.imageCategories || [];
    if (!Array.isArray(categories)) {
      categories = [categories];
    }

    if (singleImageFile) {
      listing.image = { url: singleImageFile.path, filename: singleImageFile.filename };
    }

    if (multiImageFiles && multiImageFiles.length > 0) {
      if (!Array.isArray(listing.images)) listing.images = [];
      multiImageFiles.forEach((file, index) => {
        const cat = categories[index] || "Living Room";
        listing.images.push({
          url: file.path,
          filename: file.filename,
          category: cat,
        });
      });
    }

    await listing.save();
    req.flash("success", "Property Listing Updated!");
    res.redirect(`/listings/${id}`);
  } catch (error) {
    console.error("Error updating listing:", error);
    req.flash("error", "Error updating listing");
    res.redirect(`/listings/${id}`);
  }
}

async function deleteListings(req, res) {
  const { id } = req.params;
  if (!mongoose.Types.ObjectId.isValid(id)) {
    if (wantsJson(req)) {
      return res.status(404).json({ success: false, error: "Listing not found" });
    }
    req.flash("error", "Listing not found");
    return res.redirect("/listings");
  }

  const deletedListing = await Listing.findByIdAndDelete(id);
  if (!deletedListing) {
    if (wantsJson(req)) {
      return res.status(404).json({ success: false, error: "Listing not found" });
    }
    req.flash("error", "Listing not found");
    return res.redirect("/listings");
  }

  if (wantsJson(req)) {
    return res.json({ success: true, message: "Property Listing Deleted!" });
  }

  req.flash("success", "Property Listing Deleted!");
  return res.redirect("/listings");
}

async function filter(req, res, next) {
  const { id } = req.params;
  req.query = req.query || {};
  req.query.category = id;
  return index(req, res, next);
}

async function search(req, res) {
  const { title } = req.query;

  if (!title || !title.trim()) {
    req.flash("error", "Please enter a search term");
    return res.redirect("/listings");
  }

  try {
    const cleanedTitle = title.trim();
    const searchPattern = new RegExp(escapeRegex(cleanedTitle), "i");

    const allListings = await Listing.find({
      $or: [
        { title: searchPattern },
        { location: searchPattern },
        { country: searchPattern },
        { description: searchPattern }
      ],
    });

    if (allListings.length === 0) {
      req.flash("error", `No properties found matching "${cleanedTitle}"`);
      return res.redirect("/listings");
    }

    res.render("listings/index.ejs", { allListings, reqQuery: { location: cleanedTitle } });
  } catch (error) {
    console.error("Search error:", error);
    req.flash("error", "An error occurred while searching");
    res.redirect("/listings");
  }
}

async function aiSearch(req, res) {
  const { q } = req.query;

  if (!q || !q.trim()) {
    req.flash("error", "Please enter a natural language search query");
    return res.redirect("/listings");
  }

  const cleanedQuery = q.trim();

  try {
    const { parseNaturalSearch } = require("../services/aiService.js");
    const aiResult = await parseNaturalSearch(cleanedQuery);

    const conditions = [];
    const interpretedTags = [];

    if (aiResult.success && aiResult.data) {
      const p = aiResult.data;

      if (p.maxPrice) {
        conditions.push({ price: { $lte: p.maxPrice } });
        interpretedTags.push(`Under ₹${p.maxPrice.toLocaleString("en-IN")}`);
      }
      if (p.bedrooms) {
        conditions.push(p.bedrooms >= 3 ? { bedrooms: { $gte: p.bedrooms } } : { bedrooms: p.bedrooms });
        interpretedTags.push(`${p.bedrooms} BHK`);
      }
      if (p.furnishing) {
        conditions.push({ furnishing: new RegExp(escapeRegex(p.furnishing), "i") });
        interpretedTags.push(p.furnishing);
      }
      if (p.category) {
        const catCond = buildCategoryCondition(p.category);
        if (catCond) conditions.push(catCond);
        if (p.propertyType) interpretedTags.push(p.propertyType);
      }
      if (p.location) {
        const locRegex = new RegExp(escapeRegex(p.location), "i");
        conditions.push({
          $or: [
            { location: locRegex },
            { title: locRegex },
            { country: locRegex }
          ],
        });
        interpretedTags.push(p.location);
      }
      if (p.amenities && p.amenities.length > 0) {
        const amRegexes = p.amenities.map((a) => new RegExp(escapeRegex(a), "i"));
        conditions.push({ amenities: { $in: amRegexes } });
        p.amenities.forEach((a) => interpretedTags.push(a));
      }
      if (p.keywords) {
        const kwRegex = new RegExp(escapeRegex(p.keywords), "i");
        conditions.push({
          $or: [
            { title: kwRegex },
            { description: kwRegex },
            { location: kwRegex }
          ],
        });
      }
    }

    let query = conditions.length > 0 ? { $and: conditions } : {};

    if (Object.keys(query).length === 0) {
      const searchPattern = new RegExp(escapeRegex(cleanedQuery), "i");
      query = {
        $or: [
          { title: searchPattern },
          { location: searchPattern },
          { country: searchPattern },
          { description: searchPattern }
        ],
      };
    }

    let allListings = await Listing.find(query);

    if (allListings.length === 0) {
      const fallbackPattern = new RegExp(escapeRegex(cleanedQuery), "i");
      allListings = await Listing.find({
        $or: [
          { title: fallbackPattern },
          { location: fallbackPattern },
          { country: fallbackPattern },
          { description: fallbackPattern }
        ],
      });
    }

    if (allListings.length === 0) {
      req.flash("error", `No properties found matching: "${cleanedQuery}"`);
      return res.redirect("/listings");
    }

    const interpretedQuery = {};
    if (aiResult.success && aiResult.data) {
      const p = aiResult.data;
      if (p.location) interpretedQuery.location = p.location;
      if (p.maxPrice) interpretedQuery.maxPrice = String(p.maxPrice);
      if (p.bedrooms !== null && p.bedrooms !== undefined) interpretedQuery.bedrooms = String(p.bedrooms);
      if (p.furnishing) interpretedQuery.furnishing = p.furnishing;
      if (p.category) interpretedQuery.category = String(p.category);
      if (Array.isArray(p.amenities) && p.amenities.length > 0) interpretedQuery.amenities = p.amenities;
      if (p.keywords) interpretedQuery.keywords = p.keywords;
    }
    if (!interpretedQuery.location && conditions.length === 0) {
      interpretedQuery.location = cleanedQuery;
    }

    res.render("listings/index.ejs", {
      allListings,
      aiSearchQuery: cleanedQuery,
      interpretedTags,
      isAiSearch: true,
      reqQuery: interpretedQuery,
    });
  } catch (error) {
    console.error("AI Search Error:", error);
    req.flash("error", "An error occurred during search.");
    res.redirect("/listings");
  }
}

module.exports = {
  index,
  renderNewForm,
  showListings,
  createListings,
  renderEditForm,
  updateListings,
  deleteListings,
  filter,
  search,
  aiSearch,
  buildListingFilterQuery,
  buildCategoryCondition,
};
