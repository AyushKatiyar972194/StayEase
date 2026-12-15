const express = require("express");
const router = express.Router();
const wrapAsync = require("../utils/wrapAsync.js");
const passport = require("passport");
const { saveRedirectUrl } = require("../utils/middleware.js");
const { createRateLimiter } = require("../utils/rateLimiter.js");
const {
  signupForm,
  signup,
  loginForm,
  login,
  logout,
  forgotPassword,
  resetPassword,
  resetPasswordForm,
  verifyEmail
} = require("../controllers/users.js");

const authLimiter = createRateLimiter({
  windowMs: 15 * 60 * 1000,
  max: 30,
  message: "Too many authentication attempts. Please wait a few minutes and try again."
});

router.route("/signup")
  .get(signupForm)
  .post(authLimiter, wrapAsync(signup));

router.route("/login")
  .get(loginForm)
  .post(
    authLimiter,
    saveRedirectUrl,
    passport.authenticate("local", {
      failureRedirect: "/login",
      failureFlash: true,
    }),
    login
  );

router.post("/logout", logout);

// Forgot password routes
router.route("/forgot-password")
  .get((req, res) => res.render("users/forgot-password.ejs"))
  .post(authLimiter, wrapAsync(forgotPassword));

// Reset password routes
router.route("/reset-password/:token")
  .get(wrapAsync(resetPasswordForm))
  .post(authLimiter, wrapAsync(resetPassword));

// Email verification route
router.get("/verify-email/:token", wrapAsync(verifyEmail));

module.exports = router;
