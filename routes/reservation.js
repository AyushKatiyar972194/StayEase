const express = require("express");
const router = express.Router();
const { isLoggedIn } = require("../utils/middleware");
const {
    createReservation,
    verifyPayment,
    handleSuccess,
    handleFailure,
    getUserReservations,
    renderReservationForm,
    cancelReservation
} = require("../controllers/reservations");

// Render reservation form
router.get("/new/:id", isLoggedIn, renderReservationForm);

// Create a new reservation
router.post("/", isLoggedIn, createReservation);

// Get user's reservations
router.get("/my-reservations", isLoggedIn, getUserReservations);

// Verify Razorpay payment
router.post("/verify-payment", isLoggedIn, verifyPayment);

// Handle successful payment
router.get("/success", isLoggedIn, handleSuccess);

// Handle failed payment
router.get("/failed", isLoggedIn, handleFailure);

// Cancel a reservation
router.post("/:id/cancel", isLoggedIn, cancelReservation);

module.exports = router;
