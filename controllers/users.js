const User = require("../models/user.js");
const crypto = require("crypto");
const nodemailer = require("nodemailer");
const { sanitizeRedirectUrl } = require("../utils/helpers.js");

function getMailTransporter() {
  const emailUser = (process.env.EMAIL_USER || "").trim();
  const emailPass = (process.env.EMAIL_PASS || "").replace(/\s+/g, "");
  if (!emailUser || !emailPass) {
    return null;
  }
  return nodemailer.createTransport({
    service: "gmail",
    auth: {
      user: emailUser,
      pass: emailPass
    }
  });
}

function signupForm(req, res) {
  res.render("users/signup.ejs");
}

async function signup(req, res, next) {
  try {
    let { username, email, password, confirmPassword } = req.body;
    email = typeof email === "string" ? email.trim().toLowerCase() : "";
    username = typeof username === "string" ? username.trim() : "";

    if (!email || !username || !password) {
      req.flash("error", "All fields are required.");
      return res.redirect("/signup");
    }

    if (password.length < 6) {
      req.flash("error", "Password must be at least 6 characters long.");
      return res.redirect("/signup");
    }

    if (password !== confirmPassword) {
      req.flash("error", "Passwords do not match.");
      return res.redirect("/signup");
    }

    const existingUser = await User.findOne({ email });
    if (existingUser) {
      req.flash("error", "Email is already registered.");
      return res.redirect("/signup");
    }

    const newUser = new User({ email, username });
    const registeredUser = await User.register(newUser, password);

    const verificationToken = crypto.randomBytes(20).toString("hex");
    registeredUser.verificationToken = verificationToken;
    registeredUser.verificationTokenExpires = Date.now() + 24 * 3600000;
    await registeredUser.save();

    let emailSent = false;
    const transporter = getMailTransporter();
    if (transporter) {
      try {
        const verificationUrl = `${req.protocol}://${req.get("host")}/verify-email/${verificationToken}`;
        await transporter.sendMail({
          to: registeredUser.email,
          from: (process.env.EMAIL_USER || "").trim(),
          subject: "Verify your StayEase email address",
          text: `Welcome to StayEase! Please click on the following link to verify your email address:\n\n${verificationUrl}\n\nThis link will expire in 24 hours.\n`
        });
        emailSent = true;
      } catch (mailErr) {
        console.warn("Signup verification email skipped/failed:", mailErr.message);
      }
    }

    req.login(registeredUser, (err) => {
      if (err) {
        return next(err);
      }
      req.flash(
        "success",
        emailSent
          ? "Welcome to StayEase! Please check your email to verify your account."
          : "Welcome to StayEase! Your account has been created."
      );
      return res.redirect("/listings");
    });
  } catch (e) {
    console.error("Signup error:", e);
    req.flash("error", e.message || "Unable to complete signup.");
    return res.redirect("/signup");
  }
}

async function verifyEmail(req, res) {
  try {
    const user = await User.findOne({
      verificationToken: req.params.token,
      verificationTokenExpires: { $gt: Date.now() }
    });

    if (!user) {
      req.flash("error", "Email verification token is invalid or has expired.");
      return res.redirect("/login");
    }

    user.isVerified = true;
    user.verificationToken = undefined;
    user.verificationTokenExpires = undefined;
    await user.save();

    req.flash("success", "Your email has been verified. You can now log in.");
    return res.redirect("/login");
  } catch (error) {
    console.error("Email verification error:", error);
    req.flash("error", "An error occurred during email verification.");
    return res.redirect("/login");
  }
}

function loginForm(req, res) {
  res.render("users/login.ejs");
}

function login(req, res) {
  if (req.session && req.session.cookie) {
    if (req.body.rememberMe) {
      req.session.cookie.maxAge = 1000 * 60 * 60 * 24 * 30;
    } else {
      req.session.cookie.expires = false;
    }
  }
  req.flash("success", "Welcome back to StayEase!");
  const redirectUrl = sanitizeRedirectUrl(res.locals.redirectUrl, "/listings");
  return res.redirect(redirectUrl);
}

function logout(req, res, next) {
  req.logout((err) => {
    if (err) {
      console.error("Logout error:", err);
      return next(err);
    }
    req.flash("success", "You have been logged out!");
    return res.redirect("/listings");
  });
}

async function forgotPassword(req, res) {
  try {
    const email = typeof req.body.email === "string" ? req.body.email.trim().toLowerCase() : "";
    if (!email) {
      req.flash("error", "Please enter a valid email address.");
      return res.redirect("/forgot-password");
    }

    const user = await User.findOne({ email });
    if (!user) {
      req.flash("error", "No account with that email address exists.");
      return res.redirect("/forgot-password");
    }

    const transporter = getMailTransporter();
    if (!transporter) {
      req.flash("error", "Email reset service is temporarily unavailable on this server.");
      return res.redirect("/forgot-password");
    }

    const token = crypto.randomBytes(20).toString("hex");
    user.resetPasswordToken = token;
    user.resetPasswordExpires = Date.now() + 3600000;
    await user.save();

    const resetUrl = `${req.protocol}://${req.get("host")}/reset-password/${token}`;
    try {
      await transporter.sendMail({
        to: user.email,
        from: (process.env.EMAIL_USER || "").trim(),
        subject: "StayEase Password Reset & Account Reminder",
        text: buildResetEmailText({ username: user.username, resetUrl })
      });
    } catch (mailErr) {
      user.resetPasswordToken = undefined;
      user.resetPasswordExpires = undefined;
      await user.save();
      throw mailErr;
    }

    req.flash("success", "Check your email for password reset instructions.");
    return res.redirect("/login");
  } catch (error) {
    console.error("Forgot password error:", error);
    req.flash("error", "Unable to send reset email right now. Please try again.");
    return res.redirect("/forgot-password");
  }
}

async function resetPasswordForm(req, res) {
  try {
    const user = await User.findOne({
      resetPasswordToken: req.params.token,
      resetPasswordExpires: { $gt: Date.now() }
    });

    if (!user) {
      req.flash("error", "Password reset token is invalid or has expired.");
      return res.redirect("/forgot-password");
    }

    return res.render("users/reset-password.ejs", { token: req.params.token });
  } catch (error) {
    console.error("Reset password form error:", error);
    req.flash("error", "An error occurred. Please try again.");
    return res.redirect("/forgot-password");
  }
}

async function resetPassword(req, res) {
  try {
    const { password, confirmPassword } = req.body;
    if (!password || password.length < 6) {
      req.flash("error", "Password must be at least 6 characters long.");
      return res.redirect(`/reset-password/${req.params.token}`);
    }
    if (confirmPassword !== undefined && password !== confirmPassword) {
      req.flash("error", "Passwords do not match.");
      return res.redirect(`/reset-password/${req.params.token}`);
    }

    const user = await User.findOne({
      resetPasswordToken: req.params.token,
      resetPasswordExpires: { $gt: Date.now() }
    });

    if (!user) {
      req.flash("error", "Password reset token is invalid or has expired.");
      return res.redirect("/forgot-password");
    }

    await user.setPassword(password);
    user.resetPasswordToken = undefined;
    user.resetPasswordExpires = undefined;
    await user.save();

    req.flash("success", "Your password has been updated. Please log in.");
    return res.redirect("/login");
  } catch (error) {
    console.error("Reset password error:", error);
    req.flash("error", "An error occurred. Please try again.");
    return res.redirect("/forgot-password");
  }
}

function buildResetEmailText({ username, resetUrl }) {
  const cleanUser = typeof username === "string" && username.trim() ? username.trim() : null;
  const usernameSection = cleanUser ? `Your StayEase username: ${cleanUser}\n\n` : "";
  return (
    `You requested a password reset for your StayEase account.\n\n` +
    usernameSection +
    `Click the following link to reset your password (valid for 1 hour):\n\n` +
    `${resetUrl}\n\n` +
    `If you did not request this, please ignore this email.\n`
  );
}

module.exports = {
  signupForm,
  signup,
  loginForm,
  login,
  logout,
  forgotPassword,
  resetPassword,
  resetPasswordForm,
  verifyEmail,
  buildResetEmailText
};
