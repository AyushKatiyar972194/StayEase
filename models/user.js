const mongoose = require("mongoose");
const Schema = mongoose.Schema;
const passportLocalMongoose = require("passport-local-mongoose");

const userSchema = new Schema({
    email: {
        type: String,
        required: true,
        unique: true,
        lowercase: true,
        trim: true
    },
    username: {
        type: String,
        trim: true
    },
    name: {
        givenName: String,
        familyName: String
    },
    googleId: {
        type: String,
        unique: true,
        sparse: true
    },
    isVerified: {
        type: Boolean,
        default: false
    },
    verificationToken: String,
    verificationTokenExpires: Date,
    resetPasswordToken: String,
    resetPasswordExpires: Date,
    searchHistory: [String],
    viewedProperties: [{
        type: Schema.Types.ObjectId,
        ref: "Listing"
    }],
    preferences: {
        maxBudget: Number,
        preferredLocation: String,
        category: Number
    }
});

// Virtual for full name
userSchema.virtual('fullName').get(function() {
    const rawName = typeof this.get === 'function' ? this.get('name') : this.name;
    if (typeof rawName === 'string' && rawName.trim()) {
        return rawName.trim();
    }
    if (rawName && typeof rawName === 'object') {
        const composed = `${rawName.givenName || ''} ${rawName.familyName || ''}`.trim();
        if (composed) return composed;
    }
    return this.username || 'User';
});

// Virtual for display name
userSchema.virtual('displayName').get(function() {
    return this.username || this.fullName || this.email.split('@')[0];
});

userSchema.plugin(passportLocalMongoose);

module.exports = mongoose.model("User", userSchema);