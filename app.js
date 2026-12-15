if (process.env.NODE_ENV !== "production") {
    require("dotenv").config();
}

const express = require("express");
const app = express();
const mongoose = require("mongoose");
const path = require("path");
const methodOverride = require("method-override");
const engine = require("ejs-mate");
const ExpressError = require("./utils/ExpressError.js");
const session = require("express-session");
const MongoStore = require("connect-mongo");
const flash = require("connect-flash");
const passport = require("passport");
const LocalStrategy = require("passport-local");
const User = require("./models/user.js");
const GoogleStrategy = require("passport-google-oauth20").Strategy;
const { wantsJson, sanitizeRedirectUrl } = require("./utils/helpers.js");

const listingRouter = require("./routes/listing.js");
const reviewRouter = require("./routes/review.js");
const userRouter = require("./routes/user.js");
const reservationRouter = require("./routes/reservation.js");
const aiRouter = require("./routes/ai.js");

app.set("trust proxy", 1);
app.use(express.urlencoded({ extended: true }));
app.use(express.json());
app.use(methodOverride("_method"));
app.set("view engine", "ejs");
app.set("views", path.join(__dirname, "views"));
app.engine("ejs", engine);
app.use(express.static(path.join(__dirname, "public")));

// Lightweight health check available even before session/DB initialization
app.get("/health", (req, res) => {
    res.status(200).json({
        status: "ok",
        dbState: mongoose.connection.readyState,
        dbConfigured: Boolean(process.env.ATLASDB_URL),
        uptime: Math.floor(process.uptime()),
    });
});

const LOCAL_DB_URL = "mongodb://127.0.0.1:27017/stayease";
const dbUrl = process.env.ATLASDB_URL || LOCAL_DB_URL;
const sessionSecret = process.env.SECRET || "stayease-dev-secret-change-in-prod";

if (process.env.NODE_ENV === "production" && !process.env.SECRET) {
    console.error("WARNING: SECRET environment variable is not set in production.");
}

async function connectDatabase() {
    if (mongoose.connection.readyState === 1) {
        return mongoose.connection.getClient();
    }
    if (!globalThis.__stayeaseDbPromise) {
        globalThis.__stayeaseDbPromise = (async () => {
            try {
                await mongoose.connect(dbUrl, { serverSelectionTimeoutMS: 15000 });
                console.log("connected to DB");
            } catch (err) {
                if (process.env.NODE_ENV !== "production" && dbUrl !== LOCAL_DB_URL) {
                    console.warn("Primary ATLASDB_URL unreachable, falling back to local MongoDB:", err.message);
                    await mongoose.connect(LOCAL_DB_URL, { serverSelectionTimeoutMS: 5000 });
                    console.log("connected to local fallback DB");
                } else {
                    globalThis.__stayeaseDbPromise = null;
                    throw err;
                }
            }
            return mongoose.connection.getClient();
        })();
    }
    return globalThis.__stayeaseDbPromise;
}

// Ensure MongoDB connection completes before session/auth/DB-backed routes on serverless cold starts
app.use(async (req, res, next) => {
    if (process.env.SKIP_MONGO_STORE === "true") return next();
    if (process.env.NODE_ENV === "production" && !process.env.ATLASDB_URL) return next();
    if (mongoose.connection.readyState !== 1) {
        try {
            await connectDatabase();
        } catch (err) {
            console.error("Database connection unavailable:", err.message);
        }
    }
    return next();
});

const sessionOptions = {
    secret: sessionSecret,
    resave: false,
    saveUninitialized: false,
    cookie: {
        maxAge: 1000 * 60 * 60 * 24 * 7,
        httpOnly: true,
        secure: process.env.NODE_ENV === "production",
        sameSite: "lax",
    },
};

const hasRemoteDb = Boolean(process.env.ATLASDB_URL);
if (process.env.SKIP_MONGO_STORE !== "true" && (process.env.NODE_ENV !== "production" || hasRemoteDb)) {
    const store = (process.env.NODE_ENV === "production" && hasRemoteDb)
        ? MongoStore.create({
            mongoUrl: dbUrl,
            mongoOptions: { serverSelectionTimeoutMS: 15000, maxPoolSize: 5 },
            crypto: {
                secret: sessionSecret,
            },
            touchAfter: 24 * 3600,
        })
        : MongoStore.create({
            clientPromise: connectDatabase().catch((err) => {
                console.error("Database connection error:", err.message);
                throw err;
            }),
            crypto: {
                secret: sessionSecret,
            },
            touchAfter: 24 * 3600,
        });

    if (store.collectionP && typeof store.collectionP.catch === "function") {
        store.collectionP.catch((err) => {
            console.error("MongoStore initialization error:", err.message);
        });
    }
    store.on("error", (err) => {
        console.error("Session store error:", err);
    });
    sessionOptions.store = store;
} else if (process.env.NODE_ENV === "production" && !hasRemoteDb) {
    console.warn("WARNING: ATLASDB_URL is not configured in production; using ephemeral session store until configured.");
}

app.use(session(sessionOptions));
app.use(flash());

app.use(passport.initialize());
app.use(passport.session());

passport.use(new LocalStrategy(User.authenticate()));

async function generateUniqueUsername(baseName) {
    const cleaned = (baseName || "user").trim().replace(/\s+/g, "_").slice(0, 24) || "user";
    let candidate = cleaned;
    let attempt = 0;
    while (await User.exists({ username: candidate })) {
        attempt += 1;
        candidate = `${cleaned}_${Math.floor(1000 + Math.random() * 9000)}`;
        if (attempt > 10) {
            candidate = `${cleaned}_${Date.now()}`;
            break;
        }
    }
    return candidate;
}

function applyGoogleProfileToUser(user, profile) {
    if (!user.googleId) {
        user.googleId = profile.id;
    }
    if (!user.isVerified) {
        user.isVerified = true;
    }

    const existingRawName = user.get("name");
    const hasNameObject =
        existingRawName &&
        typeof existingRawName === "object" &&
        !Array.isArray(existingRawName);

    const existingGiven = hasNameObject
        ? existingRawName.givenName
        : typeof existingRawName === "string" && existingRawName.trim()
            ? existingRawName.trim()
            : null;
    const existingFamily = hasNameObject ? existingRawName.familyName : null;

    const resolvedGiven =
        existingGiven ||
        profile.name?.givenName ||
        profile.displayName?.split(" ")[0] ||
        null;
    const resolvedFamily =
        existingFamily ||
        profile.name?.familyName ||
        profile.displayName?.split(" ").slice(1).join(" ") ||
        null;

    // Always write via user.set("name", ...) so legacy string values like "Admin" are cleanly replaced
    user.set("name", {
        givenName: resolvedGiven,
        familyName: resolvedFamily,
    });
}

const hasGoogleOAuth = Boolean(
    process.env.GOOGLE_CLIENT_ID &&
    process.env.GOOGLE_CLIENT_SECRET
);

if (hasGoogleOAuth) {
    passport.use(
        new GoogleStrategy(
            {
                clientID: process.env.GOOGLE_CLIENT_ID,
                clientSecret: process.env.GOOGLE_CLIENT_SECRET,
                callbackURL: process.env.CALLBACK_URL || "/auth/google/callback",
                proxy: true,
            },
            async function (accessToken, refreshToken, profile, done) {
                try {
                    const email = profile.emails?.[0]?.value?.toLowerCase()?.trim();
                    if (!email) {
                        return done(new Error("Google account did not return an email address."));
                    }

                    let user = await User.findOne({
                        $or: [{ email }, { googleId: profile.id }],
                    });

                    if (!user) {
                        const name = {
                            givenName: profile.name?.givenName || profile.displayName?.split(" ")[0] || null,
                            familyName: profile.name?.familyName || profile.displayName?.split(" ").slice(1).join(" ") || null,
                        };
                        const uniqueUsername = await generateUniqueUsername(
                            profile.displayName || email.split("@")[0]
                        );

                        user = new User({
                            email,
                            googleId: profile.id,
                            name,
                            username: uniqueUsername,
                            isVerified: true,
                        });
                        await user.save();
                    } else {
                        applyGoogleProfileToUser(user, profile);
                        if (!user.username) {
                            user.username = await generateUniqueUsername(
                                profile.displayName || email.split("@")[0]
                            );
                        }
                        await user.save();
                    }

                    if (!user._id) {
                        return done(new Error("Invalid user object created"));
                    }
                    return done(null, user);
                } catch (err) {
                    console.error("Error in Google OAuth strategy:", err);
                    return done(err);
                }
            }
        )
    );
}

passport.serializeUser((user, done) => {
    try {
        if (!user || !user._id) {
            return done(new Error("Invalid user object"));
        }
        return done(null, user._id.toString());
    } catch (err) {
        return done(err);
    }
});

passport.deserializeUser(async (id, done) => {
    try {
        if (!id || typeof id !== "string" || !mongoose.Types.ObjectId.isValid(id)) {
            return done(null, false);
        }
        const user = await User.findById(id);
        if (!user) {
            return done(null, false);
        }
        return done(null, user);
    } catch (err) {
        return done(err);
    }
});

app.use((req, res, next) => {
    res.locals.success = req.flash("success");
    res.locals.error = req.flash("error");
    res.locals.currUser = req.user || null;
    res.locals.razorpayKeyId = process.env.RAZORPAY_KEY_ID || "";
    res.locals.isGoogleAuthEnabled = hasGoogleOAuth;
    next();
});

// Root & Contact routes
app.get("/", (req, res) => {
    res.redirect("/listings");
});

app.get("/contact", (req, res) => {
    res.render("contact.ejs");
});

// Google Auth Routes
app.get("/auth/google", (req, res, next) => {
    if (!hasGoogleOAuth) {
        req.flash("error", "Google Sign-In is not configured on this server.");
        return res.redirect("/login");
    }
    return passport.authenticate("google", {
        scope: ["profile", "email"],
        prompt: "select_account",
    })(req, res, next);
});

app.get(
    "/auth/google/callback",
    (req, res, next) => {
        if (!hasGoogleOAuth) {
            req.flash("error", "Google Sign-In is not configured on this server.");
            return res.redirect("/login");
        }
        return passport.authenticate("google", {
            failureRedirect: "/login",
            failureFlash: true,
        })(req, res, next);
    },
    (req, res) => {
        const redirectUrl = sanitizeRedirectUrl(req.session.redirectUrl, "/listings");
        delete req.session.redirectUrl;
        req.flash("success", "Welcome to StayEase!");
        res.redirect(redirectUrl);
    }
);

app.use("/listings", listingRouter);
app.use("/listings/:id/reviews", reviewRouter);
app.use("/reservations", reservationRouter);
app.use("/api/ai", aiRouter);
app.use("/", userRouter);

app.all("*", (req, res, next) => {
    next(new ExpressError(404, "Page Not Found!"));
});

app.use((err, req, res, next) => {
    if (res.headersSent) {
        return next(err);
    }

    let statusCode = err.statusCode || err.status || 500;
    let message = err.message || "Something went wrong!";

    if (err.name === "MulterError") {
        statusCode = 400;
        if (err.code === "LIMIT_FILE_SIZE") {
            message = "Uploaded image is too large. Maximum allowed size is 4 MB per file.";
        }
    } else if (err.name === "CastError") {
        statusCode = 404;
        message = "Requested resource was not found.";
    } else if (err.name === "ValidationError") {
        statusCode = 400;
    }

    if (statusCode >= 500) {
        console.error("Unhandled Server Error:", err);
        if (process.env.NODE_ENV === "production") {
            message = "Something went wrong on our end. Please try again later.";
        }
    }

    if (wantsJson(req)) {
        return res.status(statusCode).json({
            success: false,
            error: message,
            message,
        });
    }

    return res.status(statusCode).render("listings/error.ejs", { message, statusCode });
});

if (require.main === module) {
    const port = process.env.PORT || 8080;
    app.listen(port, () => {
        console.log(`Server is listening to port ${port}`);
    });
}

module.exports = app;
module.exports.generateUniqueUsername = generateUniqueUsername;
module.exports.connectDatabase = connectDatabase;
module.exports.applyGoogleProfileToUser = applyGoogleProfileToUser;
