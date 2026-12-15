const cloudinary = require('cloudinary').v2;
const { CloudinaryStorage } = require('multer-storage-cloudinary');

if (process.env.CLOUD_NAME && process.env.CLOUD_API_KEY && process.env.CLOUD_API_SECRET) {
    cloudinary.config({
        cloud_name: process.env.CLOUD_NAME,
        api_key: process.env.CLOUD_API_KEY,
        api_secret: process.env.CLOUD_API_SECRET
    });
}

const MAX_FILE_SIZE = 4 * 1024 * 1024; // 4 MB (fits within Vercel 4.5 MB body limit)

const storage = new CloudinaryStorage({
    cloudinary: cloudinary,
    params: {
      folder: 'stayease_DEV',
      allowedFormats: ["png", "jpg", "jpeg", "webp"]
    },
});

module.exports = {
    cloudinary,
    storage,
    MAX_FILE_SIZE
};