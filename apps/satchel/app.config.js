// app.json is the whole config for iOS. This only adds the Google Play overlay when an eas.json Play profile sets
// PLAY_VARIANT (ops/play-variant.cjs); otherwise the config is returned unchanged.
const withPlayVariant = require('./ops/play-variant.cjs');
module.exports = ({ config }) => withPlayVariant(config);
