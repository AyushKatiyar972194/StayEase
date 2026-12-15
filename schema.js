const Joi = require('joi');

const stringOrArray = Joi.alternatives().try(
    Joi.array().items(Joi.string().allow("", null)),
    Joi.string().allow("", null)
);

module.exports.listingSchema = Joi.object({
    listing: Joi.object({
        title: Joi.string().trim().required(),
        description: Joi.string().trim().required(),
        location: Joi.string().trim().required(),
        country: Joi.string().trim().required(),
        price: Joi.number().required().min(0),
        image: Joi.string().allow("", null),
        images: Joi.alternatives().try(Joi.array(), Joi.string().allow("", null)),
        imageCategories: stringOrArray,
        category: Joi.alternatives().try(Joi.number(), Joi.string().allow("", null)),
        bedrooms: Joi.number().allow("", null).min(0),
        furnishing: Joi.string().allow("", null),
        amenities: stringOrArray,
        highlights: stringOrArray
    }).required()
});

module.exports.reviewSchema = Joi.object({
    review: Joi.object({
        rating: Joi.number().required().min(1).max(5),
        comment: Joi.string().trim().required(),
    }).required(),
});