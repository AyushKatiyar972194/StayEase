const mongoose = require("mongoose");
const Razorpay = require("razorpay");
const crypto = require("crypto");
const Reservation = require("../models/reservation");
const Listing = require("../models/listing");
const User = require("../models/user");
const { wantsJson } = require("../utils/helpers");

function getRazorpayClient() {
    const keyId = process.env.RAZORPAY_KEY_ID;
    const keySecret = process.env.RAZORPAY_KEY_SECRET;
    if (!keyId || !keySecret) {
        return null;
    }
    return new Razorpay({
        key_id: keyId,
        key_secret: keySecret
    });
}

function validateDates(checkIn, checkOut) {
    const checkInDate = new Date(checkIn);
    const checkOutDate = new Date(checkOut);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const maxFutureDate = new Date();
    maxFutureDate.setFullYear(today.getFullYear() + 1);

    if (isNaN(checkInDate.getTime()) || isNaN(checkOutDate.getTime())) {
        return { valid: false, error: "Invalid date format" };
    }

    if (checkInDate < today) {
        return { valid: false, error: "Check-in date cannot be in the past" };
    }

    if (checkOutDate <= checkInDate) {
        return { valid: false, error: "Check-out date must be after check-in date" };
    }

    if (checkInDate > maxFutureDate) {
        return { valid: false, error: "Check-in date cannot be more than 1 year in the future" };
    }

    if (checkOutDate > maxFutureDate) {
        return { valid: false, error: "Check-out date cannot be more than 1 year in the future" };
    }

    const nights = Math.ceil((checkOutDate - checkInDate) / (1000 * 60 * 60 * 24));
    if (nights < 1) {
        return { valid: false, error: "Booking must be for at least 1 night" };
    }

    return {
        valid: true,
        checkInDate,
        checkOutDate,
        nights
    };
}

function computeServerPrice(pricePerNight, nights) {
    const numericPrice = Number(pricePerNight);
    if (!numericPrice || isNaN(numericPrice) || numericPrice <= 0 || !nights || nights < 1) {
        return null;
    }
    const subtotal = numericPrice * nights;
    const taxes = subtotal * 0.18;
    const totalPrice = Math.round((subtotal + taxes) * 100) / 100;
    return { subtotal, taxes, totalPrice };
}

function calculateCancellationPolicy(reservation, now = new Date()) {
    if (reservation.status === "pending") {
        return {
            refundAmount: 0,
            cancellationFee: 0,
            cancellationReason: "Pending booking cancelled prior to payment completion",
            refundStatus: "not_applicable"
        };
    }

    const bookingTime = new Date(reservation.createdAt);
    const hoursSinceBooking = (now - bookingTime) / (1000 * 60 * 60);
    const hasCheckedIn = now >= new Date(reservation.checkIn);

    if (!hasCheckedIn && hoursSinceBooking <= 1) {
        return {
            refundAmount: reservation.totalPrice,
            cancellationFee: 0,
            cancellationReason: "Cancelled within 1 hour (100% Refund Issued)",
            refundStatus: "pending"
        };
    }

    return {
        refundAmount: 0,
        cancellationFee: reservation.totalPrice,
        cancellationReason: hasCheckedIn
            ? "Cancelled on/after check-in date (Non-Refundable Policy Applied)"
            : "Cancelled after 1 hour (Non-Refundable Policy Applied)",
        refundStatus: "not_applicable"
    };
}

function verifyRazorpaySignature(orderId, paymentId, signature, secret) {
    if (!orderId || !paymentId || !signature || !secret) return false;
    const body = `${orderId}|${paymentId}`;
    const expectedSignature = crypto
        .createHmac("sha256", secret)
        .update(body)
        .digest("hex");

    const sigBuf = Buffer.from(String(signature), "utf8");
    const expectedBuf = Buffer.from(expectedSignature, "utf8");
    if (sigBuf.length !== expectedBuf.length) {
        return false;
    }
    return crypto.timingSafeEqual(sigBuf, expectedBuf);
}

// Create a new reservation and Razorpay order
async function createReservation(req, res) {
    try {
        if (!req.user) {
            return res.status(401).json({
                success: false,
                error: "Please login to make a reservation"
            });
        }

        const dbUser = req.user;
        const { listingId, checkIn, checkOut, numberOfGuests } = req.body;
        const parsedGuests = parseInt(numberOfGuests, 10);

        if (!listingId || !checkIn || !checkOut || !parsedGuests || parsedGuests < 1) {
            return res.status(400).json({
                success: false,
                error: "Missing or invalid booking details"
            });
        }

        if (!mongoose.Types.ObjectId.isValid(listingId)) {
            return res.status(400).json({
                success: false,
                error: "Invalid listing ID"
            });
        }

        const dateValidation = validateDates(checkIn, checkOut);
        if (!dateValidation.valid) {
            return res.status(400).json({
                success: false,
                error: dateValidation.error
            });
        }

        const listing = await Listing.findById(listingId);
        if (!listing) {
            return res.status(404).json({
                success: false,
                error: "Listing not found"
            });
        }

        // Compute authoritative price on the server (never trust client totalPrice)
        const pricing = computeServerPrice(listing.price, dateValidation.nights);
        if (!pricing || pricing.totalPrice <= 0) {
            return res.status(400).json({
                success: false,
                error: "Invalid property pricing for reservation"
            });
        }

        // Check for date overlap with active confirmed or recent pending reservations
        const existingOverlap = await Reservation.findOne({
            listing: listingId,
            status: { $in: ["confirmed", "pending"] },
            checkIn: { $lt: dateValidation.checkOutDate },
            checkOut: { $gt: dateValidation.checkInDate }
        });

        if (existingOverlap) {
            if (existingOverlap.status === "confirmed") {
                return res.status(400).json({
                    success: false,
                    error: "This property is already reserved for the selected dates. Please choose different dates."
                });
            }
            const pendingAgeMinutes = (Date.now() - new Date(existingOverlap.createdAt).getTime()) / (1000 * 60);
            if (pendingAgeMinutes < 10 && existingOverlap.user.toString() !== dbUser._id.toString()) {
                return res.status(400).json({
                    success: false,
                    error: "Another guest is currently completing checkout for these dates. Please try again in a few minutes or choose different dates."
                });
            }
        }

        const rzp = getRazorpayClient();
        if (!rzp) {
            return res.status(503).json({
                success: false,
                error: "Payment gateway is currently unavailable. Please contact support."
            });
        }

        const reservation = new Reservation({
            listing: listingId,
            user: dbUser._id,
            checkIn: dateValidation.checkInDate,
            checkOut: dateValidation.checkOutDate,
            numberOfGuests: parsedGuests,
            totalPrice: pricing.totalPrice,
            status: "pending"
        });

        await reservation.save();

        const options = {
            amount: Math.round(pricing.totalPrice * 100),
            currency: "INR",
            receipt: reservation._id.toString(),
            notes: {
                listingId: String(listingId),
                userId: dbUser._id.toString(),
                checkIn: dateValidation.checkInDate.toISOString(),
                checkOut: dateValidation.checkOutDate.toISOString()
            }
        };

        try {
            const order = await rzp.orders.create(options);
            reservation.orderId = order.id;
            await reservation.save();

            return res.json({
                success: true,
                orderId: order.id,
                amount: order.amount,
                reservationId: reservation._id
            });
        } catch (razorpayError) {
            console.error("Razorpay order creation error:", razorpayError.message);
            await Reservation.findByIdAndDelete(reservation._id);
            return res.status(500).json({
                success: false,
                error: "Failed to create payment order"
            });
        }
    } catch (error) {
        console.error("Error creating reservation:", error);
        return res.status(500).json({
            success: false,
            error: "Failed to create reservation"
        });
    }
}

// Verify Razorpay payment with ownership, idempotency, order binding, and signature checks
async function verifyPayment(req, res) {
    try {
        const {
            razorpay_order_id,
            razorpay_payment_id,
            razorpay_signature,
            reservationId
        } = req.body;

        if (!razorpay_order_id || !razorpay_payment_id || !razorpay_signature || !reservationId) {
            return res.status(400).json({
                success: false,
                error: "Missing required payment verification fields"
            });
        }

        if (!mongoose.Types.ObjectId.isValid(reservationId)) {
            return res.status(400).json({
                success: false,
                error: "Invalid reservation ID"
            });
        }

        const reservation = await Reservation.findById(reservationId);
        if (!reservation) {
            return res.status(404).json({
                success: false,
                error: "Reservation not found"
            });
        }

        if (!reservation.user.equals(req.user._id)) {
            return res.status(403).json({
                success: false,
                error: "You do not have permission to verify this reservation"
            });
        }

        if (reservation.status === "confirmed") {
            if (reservation.paymentId === razorpay_payment_id) {
                return res.json({
                    success: true,
                    message: "Payment already verified"
                });
            }
            return res.status(400).json({
                success: false,
                error: "Reservation is already confirmed"
            });
        }

        if (reservation.status !== "pending") {
            return res.status(400).json({
                success: false,
                error: `Cannot verify payment for a ${reservation.status} reservation`
            });
        }

        if (reservation.orderId && reservation.orderId !== razorpay_order_id) {
            await Reservation.findByIdAndUpdate(reservationId, {
                status: "failed",
                paymentError: "Order ID mismatch"
            });
            return res.status(400).json({
                success: false,
                error: "Payment verification failed: Order ID mismatch"
            });
        }

        const isAuthentic = verifyRazorpaySignature(
            razorpay_order_id,
            razorpay_payment_id,
            razorpay_signature,
            process.env.RAZORPAY_KEY_SECRET
        );

        if (!isAuthentic) {
            await Reservation.findByIdAndUpdate(reservationId, {
                status: "failed",
                paymentError: "Invalid signature"
            });
            return res.status(400).json({
                success: false,
                error: "Payment verification failed: Invalid signature"
            });
        }

        const rzp = getRazorpayClient();
        if (!rzp) {
            return res.status(503).json({
                success: false,
                error: "Payment gateway is currently unavailable"
            });
        }

        const order = await rzp.orders.fetch(razorpay_order_id);
        const expectedAmount = Math.round(reservation.totalPrice * 100);

        if (!order || order.currency !== "INR" || order.amount !== expectedAmount) {
            await Reservation.findByIdAndUpdate(reservationId, {
                status: "failed",
                paymentError: "Payment amount or currency mismatch"
            });
            return res.status(400).json({
                success: false,
                error: "Payment verification failed: Amount mismatch"
            });
        }

        const doubleBookingCheck = await Reservation.findOne({
            _id: { $ne: reservationId },
            listing: reservation.listing,
            status: "confirmed",
            checkIn: { $lt: reservation.checkOut },
            checkOut: { $gt: reservation.checkIn }
        });

        if (doubleBookingCheck) {
            let refundStatus = "pending";
            let refundId;
            let refundError;
            try {
                const refund = await rzp.payments.refund(razorpay_payment_id, { amount: order.amount });
                refundId = refund?.id;
                refundStatus = "processed";
            } catch (err) {
                refundError = err?.message || "Automatic refund initiation failed";
            }

            await Reservation.findByIdAndUpdate(reservationId, {
                status: "failed",
                paymentId: razorpay_payment_id,
                orderId: razorpay_order_id,
                paymentError: "Property was allotted to another guest who completed payment first",
                refundStatus,
                refundId,
                refundError
            });

            return res.status(409).json({
                success: false,
                error: "This property was allotted to another guest who completed payment first for these dates. A full refund is being processed."
            });
        }

        await Reservation.findByIdAndUpdate(reservationId, {
            status: "confirmed",
            paymentId: razorpay_payment_id,
            orderId: razorpay_order_id,
            paymentVerifiedAt: new Date()
        });

        return res.json({
            success: true,
            message: "Payment verified successfully"
        });
    } catch (error) {
        console.error("Error verifying payment:", error);
        return res.status(500).json({
            success: false,
            error: "Failed to verify payment"
        });
    }
}

// Handle successful payment
async function handleSuccess(req, res) {
    try {
        const { reservationId } = req.query;
        if (!reservationId || !mongoose.Types.ObjectId.isValid(reservationId)) {
            req.flash("error", "Invalid reservation reference");
            return res.redirect("/reservations/my-reservations");
        }

        const reservation = await Reservation.findById(reservationId)
            .populate("listing")
            .populate("user");

        if (!reservation) {
            req.flash("error", "Reservation not found");
            return res.redirect("/reservations/my-reservations");
        }

        if (!reservation.user || !reservation.user._id.equals(req.user._id)) {
            req.flash("error", "You do not have permission to view this booking");
            return res.redirect("/reservations/my-reservations");
        }

        if (reservation.status !== "confirmed") {
            req.flash("error", "This reservation payment has not been confirmed yet.");
            return res.redirect("/reservations/my-reservations");
        }

        return res.render("reservations/success.ejs", { reservation });
    } catch (error) {
        console.error("Error handling success:", error);
        req.flash("error", "Something went wrong");
        return res.redirect("/reservations/my-reservations");
    }
}

// Handle failed payment
async function handleFailure(req, res) {
    try {
        const { reservationId } = req.query;
        if (reservationId && mongoose.Types.ObjectId.isValid(reservationId)) {
            const reservation = await Reservation.findById(reservationId);
            if (
                reservation &&
                reservation.user.equals(req.user._id) &&
                reservation.status === "pending"
            ) {
                reservation.status = "failed";
                await reservation.save();
            }
        }
        return res.render("reservations/failed.ejs");
    } catch (error) {
        console.error("Error handling failure:", error);
        req.flash("error", "Payment failed. Please try again.");
        return res.redirect("/listings");
    }
}

// Get user's reservations
async function getUserReservations(req, res) {
    try {
        const user = await User.findById(req.user._id);
        if (!user) {
            req.flash("error", "User not found");
            return res.redirect("/listings");
        }

        const reservations = await Reservation.find({ user: user._id })
            .populate("listing")
            .sort("-createdAt");

        return res.render("reservations/index.ejs", { reservations });
    } catch (error) {
        console.error("Get reservations error:", error);
        req.flash("error", "Failed to fetch reservations");
        return res.redirect("/listings");
    }
}

// Render reservation form
async function renderReservationForm(req, res) {
    try {
        const { id } = req.params;
        if (!mongoose.Types.ObjectId.isValid(id)) {
            req.flash("error", "Listing not found");
            return res.redirect("/listings");
        }

        const listing = await Listing.findById(id);
        if (!listing) {
            req.flash("error", "Listing not found");
            return res.redirect("/listings");
        }
        return res.render("reservations/new.ejs", { listing });
    } catch (error) {
        console.error("Error rendering reservation form:", error);
        req.flash("error", "Error loading reservation form");
        return res.redirect("/listings");
    }
}

// Cancel a reservation
async function cancelReservation(req, res) {
    try {
        const { id } = req.params;
        if (!mongoose.Types.ObjectId.isValid(id)) {
            if (wantsJson(req)) {
                return res.status(404).json({ success: false, error: "Reservation not found" });
            }
            req.flash("error", "Reservation not found");
            return res.redirect("/reservations/my-reservations");
        }

        const reservation = await Reservation.findById(id);
        if (!reservation) {
            if (wantsJson(req)) {
                return res.status(404).json({ success: false, error: "Reservation not found" });
            }
            req.flash("error", "Reservation not found");
            return res.redirect("/reservations/my-reservations");
        }

        if (!reservation.user.equals(req.user._id)) {
            if (wantsJson(req)) {
                return res.status(403).json({
                    success: false,
                    error: "You don't have permission to cancel this reservation"
                });
            }
            req.flash("error", "You don't have permission to cancel this reservation");
            return res.redirect("/reservations/my-reservations");
        }

        if (reservation.status === "cancelled") {
            const msg = "This reservation has already been cancelled.";
            if (wantsJson(req)) {
                return res.status(400).json({ success: false, error: msg });
            }
            req.flash("error", msg);
            return res.redirect("/reservations/my-reservations");
        }

        if (reservation.status === "failed") {
            const msg = "Failed reservations cannot be cancelled.";
            if (wantsJson(req)) {
                return res.status(400).json({ success: false, error: msg });
            }
            req.flash("error", msg);
            return res.redirect("/reservations/my-reservations");
        }

        const now = new Date();
        const policy = calculateCancellationPolicy(reservation, now);

        reservation.status = "cancelled";
        reservation.cancelledAt = now;
        reservation.cancellationFee = policy.cancellationFee;
        reservation.refundAmount = policy.refundAmount;
        reservation.cancellationReason = policy.cancellationReason;
        reservation.refundStatus = policy.refundStatus;

        if (policy.refundAmount > 0 && reservation.paymentId) {
            const rzp = getRazorpayClient();
            if (rzp) {
                try {
                    const refund = await rzp.payments.refund(reservation.paymentId, {
                        amount: Math.round(policy.refundAmount * 100)
                    });
                    reservation.refundId = refund?.id;
                    reservation.refundStatus = "processed";
                } catch (refundErr) {
                    console.warn("Razorpay refund initiation error:", refundErr.message);
                    reservation.refundStatus = "pending";
                    reservation.refundError = refundErr.message;
                }
            }
        }

        await reservation.save();

        if (wantsJson(req)) {
            return res.json({
                success: true,
                message: "Reservation cancelled successfully",
                cancellationReason: reservation.cancellationReason,
                refundAmount: reservation.refundAmount,
                cancellationFee: reservation.cancellationFee,
                refundStatus: reservation.refundStatus
            });
        }

        req.flash("success", "Reservation cancelled successfully");
        return res.redirect("/reservations/my-reservations");
    } catch (error) {
        console.error("Error cancelling reservation:", error);
        if (wantsJson(req)) {
            return res.status(500).json({
                success: false,
                error: "Failed to cancel reservation"
            });
        }
        req.flash("error", "Failed to cancel reservation");
        return res.redirect("/reservations/my-reservations");
    }
}

module.exports = {
    createReservation,
    verifyPayment,
    handleSuccess,
    handleFailure,
    getUserReservations,
    renderReservationForm,
    cancelReservation,
    validateDates,
    computeServerPrice,
    calculateCancellationPolicy,
    verifyRazorpaySignature
};
