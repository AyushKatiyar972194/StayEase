const { query } = require("express");
const Listing = require("../models/listing.js");
const mbxGeocoding = require('@mapbox/mapbox-sdk/services/geocoding');
const mapToken = process.env.MAP_TOKEN;
console.log("Mapbox Token:", mapToken ? "Token exists" : "Token is missing");
const geocodingClient = mbxGeocoding({ accessToken: mapToken });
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
  14: ["citycenter", "city", "14"],
  15: ["countryside", "country", "15"],
  16: ["lakefront", "lake", "16"],
  19: ["budget", "19"],
  20: ["luxury", "20"],
  21: ["unique", "21"],
  22: ["camping", "camp", "22"],
  23: ["skiing", "ski", "23"],
  24: ["golf", "24"],
  25: ["spa", "25"],
  26: ["business", "26"]
};

async function index(req, res) {
  try {
    const { location, minPrice, maxPrice, bedrooms, furnishing, category, amenities, sort } = req.query;
    const conditions = [];

    if (location && location.trim()) {
      const locRegex = new RegExp(location.trim(), 'i');
      conditions.push({
        $or: [
          { location: locRegex },
          { title: locRegex },
          { country: locRegex },
          { description: locRegex }
        ]
      });
    }

    const priceCond = {};
    if (minPrice && !isNaN(Number(minPrice))) {
      priceCond.$gte = Number(minPrice);
    }
    if (maxPrice && !isNaN(Number(maxPrice))) {
      priceCond.$lte = Number(maxPrice);
    }
    if (Object.keys(priceCond).length > 0) {
      conditions.push({ price: priceCond });
    }

    if (bedrooms && !isNaN(Number(bedrooms))) {
      conditions.push({ bedrooms: Number(bedrooms) });
    }

    if (furnishing && furnishing.trim()) {
      conditions.push({ furnishing: new RegExp(furnishing.trim(), 'i') });
    }

    if (category) {
      const catNum = Number(category);
      const catOrConds = [];

      if (!isNaN(catNum)) {
        catOrConds.push({ category: catNum });
        catOrConds.push({ category: String(catNum) });
        const keywords = CATEGORY_MAP_TEXT[catNum] || [];
        keywords.forEach(kw => {
          const reg = new RegExp(kw, 'i');
          catOrConds.push({ title: reg });
          catOrConds.push({ description: reg });
        });
      } else {
        const catReg = new RegExp(category.trim(), 'i');
        catOrConds.push({ category: catReg });
        catOrConds.push({ title: catReg });
        catOrConds.push({ description: catReg });
      }

      if (catOrConds.length > 0) {
        conditions.push({ $or: catOrConds });
      }
    }

    if (amenities) {
      const amList = Array.isArray(amenities) ? amenities : [amenities];
      const amRegexes = amList.map(a => new RegExp(a.trim(), 'i'));
      conditions.push({ amenities: { $in: amRegexes } });
    }

    const filterQuery = conditions.length > 0 ? { $and: conditions } : {};
    let queryExec = Listing.find(filterQuery);

    if (sort === 'price_asc') {
      queryExec = queryExec.sort({ price: 1 });
    } else if (sort === 'price_desc') {
      queryExec = queryExec.sort({ price: -1 });
    } else if (sort === 'newest') {
      queryExec = queryExec.sort({ _id: -1 });
    }

    const allListings = await queryExec;

    res.render("listings/index.ejs", { allListings, reqQuery: req.query });
  } catch (err) {
    console.error("Error loading listings:", err);
    req.flash("error", "Error filtering listings");
    res.redirect("/listings");
  }
}

function renderNewForm(req, res) {
  res.render("listings/new.ejs");
}

async function showListings(req, res) {
  try {
    let { id } = req.params;
    const listing = await Listing.findById(id)
      .populate({
        path: "reviews",
        populate: {
          path: "author",
        },
      })
      .populate("owner");

    if (!listing) {
      req.flash("error", "Listing you requested does not exist!");
      return res.redirect("/listings");
    }

    // Ensure mapToken is available
    const mapToken = process.env.MAP_TOKEN;
    if (!mapToken) {
      console.error("MAP_TOKEN environment variable is not defined");
      req.flash("error", "Map configuration error");
      return res.redirect("/listings");
    }

    // Validate geometry data
    if (!listing.geometry || !listing.geometry.coordinates || !Array.isArray(listing.geometry.coordinates)) {
      console.error("Invalid geometry data for listing:", id);
      // Set default coordinates (you can adjust these as needed)
      listing.geometry = {
        type: "Point",
        coordinates: [80.9462, 26.8467] // Default coordinates for Lucknow
      };
    }

    res.render("listings/show.ejs", { listing, mapToken });
  } catch (error) {
    console.error("Error showing listing:", error);
    req.flash("error", "Error loading listing");
    res.redirect("/listings");
  }
}

async function createListings(req, res, next) {
  try {
    // Create new listing object
    const newListing = new Listing(req.body.listing);
    newListing.owner = req.user._id;
    newListing.images = [];

    // Process image uploads (single main image or multiple categorized images)
    const singleImageFile = req.file || (req.files && req.files['listing[image]'] ? req.files['listing[image]'][0] : null);
    const multiImageFiles = req.files && req.files['listing[images]'] ? req.files['listing[images]'] : [];

    let categories = req.body.listing?.imageCategories || [];
    if (!Array.isArray(categories)) {
      categories = [categories];
    }

    if (singleImageFile) {
      newListing.image = { url: singleImageFile.path, filename: singleImageFile.filename };
      newListing.images.push({
        url: singleImageFile.path,
        filename: singleImageFile.filename,
        category: categories[0] || 'Living Room'
      });
    }

    if (multiImageFiles && multiImageFiles.length > 0) {
      multiImageFiles.forEach((file, index) => {
        const cat = categories[index + (singleImageFile ? 1 : 0)] || categories[index] || 'Living Room';
        newListing.images.push({
          url: file.path,
          filename: file.filename,
          category: cat
        });
      });
    }

    if (!newListing.image && newListing.images.length > 0) {
      newListing.image = { url: newListing.images[0].url, filename: newListing.images[0].filename };
    }

    // Default fallback cover image if none uploaded
    if (!newListing.image || !newListing.image.url) {
      newListing.image = {
        url: "https://images.unsplash.com/photo-1560518883-ce09059eeffa?ixlib=rb-4.0.3&auto=format&fit=crop&w=1080&q=80",
        filename: "default_property"
      };
      newListing.images.push({
        url: newListing.image.url,
        filename: newListing.image.filename,
        category: 'Living Room'
      });
    }

    // Geocode location with fallback
    try {
      let response = await geocodingClient
        .forwardGeocode({
          query: req.body.listing.location || 'India',
          limit: 1,
        })
        .send();

      if (response && response.body && response.body.features && response.body.features.length > 0) {
        const [lng, lat] = response.body.features[0].geometry.coordinates;
        newListing.geometry = { type: "Point", coordinates: [lng, lat] };
      } else {
        newListing.geometry = { type: "Point", coordinates: [77.2090, 28.6139] };
      }
    } catch (geoErr) {
      console.warn("Geocoding failed, using fallback coordinates:", geoErr.message);
      newListing.geometry = { type: "Point", coordinates: [77.2090, 28.6139] };
    }

    // Save listing
    await newListing.save();
    console.log("Created listing successfully:", newListing._id);
    
    req.flash("success", "New Listing Created Successfully!");
    res.redirect("/listings");
  } catch (err) {
    console.error("Error creating listing:", err);
    req.flash("error", err.message || "Error creating listing");
    res.redirect("/listings/new");
  }
}

async function renderEditForm(req, res) {
  let { id } = req.params;
  const listing = await Listing.findById(id);
  if (!listing) {
    req.flash("error", "Listing you requested does not exist!");
    return res.redirect("/listings");
  }

  let originalImageUrl = listing.image?.url || '/images/placeholder.png';
  if (originalImageUrl.includes("/upload")) {
    originalImageUrl = originalImageUrl.replace("/upload", "/upload/w_250");
  }
  res.render("listings/edit.ejs", { listing, originalImageUrl });
}

async function updateListings(req, res) {
  try {
    let { id } = req.params;
    let listing = await Listing.findById(id);
    
    if (!listing) {
      req.flash("error", "Listing not found");
      return res.redirect("/listings");
    }

    // Update listing fields while preserving owner
    const updateData = { ...req.body.listing };
    delete updateData.owner; // Ensure owner field is not overwritten
    
    // Update the listing
    Object.assign(listing, updateData);
    
    // Handle image updates
    const singleImageFile = req.file || (req.files && req.files['listing[image]'] ? req.files['listing[image]'][0] : null);
    const multiImageFiles = req.files && req.files['listing[images]'] ? req.files['listing[images]'] : [];

    let categories = req.body.listing?.imageCategories || [];
    if (!Array.isArray(categories)) {
      categories = [categories];
    }

    if (singleImageFile) {
      let url = singleImageFile.path;
      let filename = singleImageFile.filename;
      listing.image = { url, filename };
    }

    if (multiImageFiles && multiImageFiles.length > 0) {
      if (!Array.isArray(listing.images)) listing.images = [];
      multiImageFiles.forEach((file, index) => {
        const cat = categories[index] || 'Living Room';
        listing.images.push({
          url: file.path,
          filename: file.filename,
          category: cat
        });
      });
    }
    
    await listing.save();
    req.flash("success", "Listing Updated!");
    res.redirect(`/listings/${id}`);
  } catch (error) {
    console.error("Error updating listing:", error);
    req.flash("error", "Error updating listing");
    res.redirect(`/listings/${id}`);
  }
}

async function deleteListings(req, res) {
  let { id } = req.params;
  let deletedListing = await Listing.findByIdAndDelete(id);
  console.log(deletedListing);
  req.flash("success", "Listing Deleted!");

  res.redirect("/listings");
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
  aiSearch
};

async function filter(req, res, next) {
  let { id } = req.params;
  req.query = req.query || {};
  req.query.category = id;
  return index(req, res, next);
}

 async function search(req, res) {
  let { title } = req.query;
  
  if (!title) {
    req.flash("error", "Please enter a search term");
    return res.redirect("/listings");
  }

  try {
    // Create a case-insensitive regex pattern for partial matches
    const searchPattern = new RegExp(title, 'i');
    
    const allListings = await Listing.find({
      $or: [
        { title: searchPattern },
        { location: searchPattern },
        { country: searchPattern }
      ]
    });

    if (allListings.length === 0) {
      req.flash("error", "No listings found matching your search");
      return res.redirect("/listings");
    }

    res.render("listings/index.ejs", { allListings });
  } catch (error) {
    console.error("Search error:", error);
    req.flash("error", "An error occurred while searching");
    res.redirect("/listings");
  }
}

async function aiSearch(req, res) {
  let { q } = req.query;
  
  if (!q || !q.trim()) {
    req.flash("error", "Please enter a natural language search query");
    return res.redirect("/listings");
  }

  try {
    const { parseNaturalSearch } = require("../services/aiService.js");
    const aiResult = await parseNaturalSearch(q.trim());

    let conditions = [];
    let interpretedTags = [];

    if (aiResult.success && aiResult.data) {
      const p = aiResult.data;

      if (p.maxPrice) {
        conditions.push({ price: { $lte: p.maxPrice } });
        interpretedTags.push(`Under ₹${p.maxPrice.toLocaleString('en-IN')}`);
      }
      if (p.bedrooms) {
        conditions.push({ bedrooms: p.bedrooms });
        interpretedTags.push(`${p.bedrooms} BHK`);
      }
      if (p.furnishing) {
        conditions.push({ furnishing: new RegExp(p.furnishing, 'i') });
        interpretedTags.push(p.furnishing);
      }
      if (p.category) {
        conditions.push({ category: p.category });
        if (p.propertyType) interpretedTags.push(p.propertyType);
      }
      if (p.location) {
        const locRegex = new RegExp(p.location, 'i');
        conditions.push({
          $or: [
            { location: locRegex },
            { title: locRegex },
            { country: locRegex }
          ]
        });
        interpretedTags.push(p.location);
      }
      if (p.amenities && p.amenities.length > 0) {
        const amRegexes = p.amenities.map(a => new RegExp(a, 'i'));
        conditions.push({ amenities: { $in: amRegexes } });
        p.amenities.forEach(a => interpretedTags.push(a));
      }
      if (p.keywords) {
        const kwRegex = new RegExp(p.keywords, 'i');
        conditions.push({
          $or: [
            { title: kwRegex },
            { description: kwRegex },
            { location: kwRegex }
          ]
        });
      }
    }

    let query = conditions.length > 0 ? { $and: conditions } : {};

    // Fallback if AI returned no conditions
    if (Object.keys(query).length === 0) {
      const searchPattern = new RegExp(q, 'i');
      query = {
        $or: [
          { title: searchPattern },
          { location: searchPattern },
          { country: searchPattern },
          { description: searchPattern }
        ]
      };
    }

    let allListings = await Listing.find(query);

    // Secondary fallback: If strict filter returns no listings, relaxed search by general query text
    if (allListings.length === 0) {
      const fallbackPattern = new RegExp(q, 'i');
      allListings = await Listing.find({
        $or: [
          { title: fallbackPattern },
          { location: fallbackPattern },
          { country: fallbackPattern },
          { description: fallbackPattern }
        ]
      });
    }

    if (allListings.length === 0) {
      req.flash("error", `No listings found matching: "${q}"`);
      return res.redirect("/listings");
    }

    res.render("listings/index.ejs", {
      allListings,
      aiSearchQuery: q,
      interpretedTags,
      isAiSearch: true
    });

  } catch (error) {
    console.error("AI Search Error:", error);
    req.flash("error", "An error occurred during search.");
    res.redirect("/listings");
  }
}