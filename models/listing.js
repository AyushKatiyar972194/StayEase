const mongoose =require("mongoose");
const Schema = mongoose.Schema;
const Review = require("./review.js");

const listingSchema = new Schema({
    title:{
        type:String,
        required:true,
    },
    description:String,
    image:{
        url:String,
        filename:String,
    },
    images:[{
        url: String,
        filename: String,
        category: {
            type: String,
            default: "Living Room"
        }
    }],
    
    price:Number,
    location:String,
    country:String,
    reviews:[
        {
            type:Schema.Types.ObjectId,
            ref:"Review"
        }
       ],

     owner: {
      type:Schema.Types.ObjectId,
      ref:"User",
     },  

     geometry:{
      type:{
        type:String,
        enum:['Point'],
        required:true
      },
      coordinates:{
        type:[Number],
        required:true
      }
     },
     category:{
      type:Number,
     },
     bedrooms: {
      type: Number,
     },
     furnishing: {
      type: String,
     },
     amenities: [String],
     highlights: [String]
}, { toJSON: { virtuals: true }, toObject: { virtuals: true } });

listingSchema.virtual('allCategorizedImages').get(function() {
    if (Array.isArray(this.images) && this.images.length > 0) {
        return this.images;
    }
    if (this.image && (this.image.url || typeof this.image === 'string')) {
        return [{
            url: this.image.url || this.image,
            filename: this.image.filename || 'default',
            category: 'Main Cover'
        }];
    }
    return [{
        url: '/images/placeholder.png',
        filename: 'placeholder',
        category: 'Main Cover'
    }];
});

listingSchema.post("findOneAndDelete", async (listing) => {
  if (listing) {
    await Review.deleteMany({ _id: { $in: listing.reviews } });
    if (mongoose.models.User) {
      await mongoose.models.User.updateMany(
        { viewedProperties: listing._id },
        { $pull: { viewedProperties: listing._id } }
      );
    }
  }
});

const Listing =mongoose.model("Listing", listingSchema);
module.exports =Listing;