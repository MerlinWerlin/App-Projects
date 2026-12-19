// English lines that differ on Android (Google Play build). Everything else is the shared English in en.ts.
// iOS never reads this file (src/state/app.tsx passes it to makeT only when Platform.OS is 'android').
// Rules: no Apple product names on Android; Google Play is named only where the store itself is meant; the maps app
// is "your maps app" (links open Google Maps URLs, src/core/mapLinks.ts); the phone lock is "fingerprint, face or
// screen lock". The trial on Android is started and kept on this phone (src/native/playStore.ts), so the trial and
// restore lines say so. Checked against en.ts keys and placeholders in android.test.ts.
import type { Catalog } from './core.ts';

export const ANDROID_EN: Catalog = {
  // Paywall (src/ui/Paywall.tsx): Google Play sells the unlock; the free trial is local to this phone.
  'access.startTrialHint': 'Starts the free trial on this phone. Nothing is charged and nothing renews.',
  'access.unlockHint': 'Opens the Google Play purchase sheet. You confirm the price there.',
  'access.noPrice': 'The Google Play price couldn’t be loaded.',
  'access.tryAgainHint': 'Asks Google Play for the price again',
  'access.restoreHint': 'Brings back your unlock from Google Play, and a free trial started on this phone',
  'access.working': 'Talking to Google Play…',
  'access.pendingBody': 'Google Play will finish this once the payment is approved.',
  'access.restoreNoneBody': 'This Google account has no Satchel unlock yet, and no free trial was started on this phone.',
  'access.restoreFailBody': 'Google Play couldn’t be reached. Try again when you’re online.',

  // Backup (no iCloud or AirDrop on Android).
  'backup.heroSubtitle': 'One file with your trips, bookings, files and lists. Keep it in your phone’s files or your own cloud storage.',
  'backup.make.body': 'Makes one .satchelbackup file with every trip, booking and attached file, your emergency card, packing lists and the other things kept on this phone. Then choose where to keep it: your phone’s files, your own cloud storage or another app.',
  'backup.docs.warning': 'The backup file will hold copies of your passport and other documents, unlocked. Keep it somewhere private, such as your own cloud storage, and don’t send it to anyone.',
  'backup.restore.body': 'Choose a .satchelbackup file from your phone’s files or your cloud storage. You see what is in it before anything changes.',
  'backup.restore.buttonHint': 'Opens your files to choose a backup',
  'itin.calendarHint': 'Choose an .ics file from your files. Its events become plans on this trip.',
  'itin.shareTip': 'Got it in an email or PDF? Open it with Satchel from your email or files app, or copy its text and paste it here. From a screenshot, use your phone’s copy-text option on the image, then paste.',
  'backup.error.newer.body': 'This backup comes from a newer version of Satchel. Update Satchel from Google Play, then try again. Nothing changed.',
  'backup.error.unreadable.body': 'The file couldn’t be read. If it is in cloud storage, wait for it to download, then try again.',
  'backup.later.body': 'Satchel doesn’t sync between devices. A backup file is how a new phone gets your trips.',

  // Directions and "open in maps": the phone's maps app.
  'dayplan.directionsA11y': 'Walking directions from {from} to {to} in your maps app',
  'dayplan.directionsHint': 'Opens your maps app with walking directions for this part. Needs a connection.',
  'dayplan.directionsFailed': 'Couldn’t open a maps app on this phone.',
  'dayplan.offline': 'Works in flight mode. Downloaded city maps show under the route; directions in your maps app need a connection.',
  'help.openMaps': 'Open in maps',
  'help.openMapsHint': 'Opens walking directions to {name} in your maps app',
  'help.openFailed': 'Couldn’t open a maps app on this phone.',
  'mapsearch.openMaps': 'Open in maps',
  'mapsearch.openMapsHint': 'Walking directions to {name} in your maps app',
  'mapsearch.openFailed': 'Couldn’t open a maps app on this phone.',
  'stay.mapsHint': 'Opens the address in your maps app',
  'toiletplus.mineOpenHint': 'Opens walking directions in your maps app',
  'toiletplus.recentSubtitle': 'The last 10 you opened in your maps app',
  'toiletplus.recentNone': 'Toilets you open in your maps app show up here.',
  'toiletplus.recentRowA11y': '{name}, walking directions in your maps app',
  'toilets.openMaps': 'Open in maps',
  'toilets.openMapsHint': 'Opens walking directions to {name} in your maps app',
  'toilets.openFailed': 'Couldn’t open a maps app on this phone.',
  'triproute.directionsHint': 'Opens your maps app with walking directions between these two stops.',
  'triproute.directionsFailed': 'Couldn’t open a maps app on this phone.',
  'wayback.maps': 'Walking directions in your maps app',
  'wayback.mapsHint': 'Opens your maps app with walking directions. Street maps need a signal unless you saved the area offline there.',
  'wayback.mapsFailed': 'Your maps app didn’t open. The compass here still works.',
  'wayback.denied': 'Satchel can’t point the way without your location. You can still open walking directions in your maps app.',
  'wayback.fallback': 'Walking directions in your maps app',
  'licences.systemMap.what': 'The map underneath is Google Maps, under Google’s terms. Satchel never sends it your trips.',

  // Sharing (no AirDrop on Android).
  'shareit.body': 'Keep a copy on another phone in case yours runs flat. It goes straight from your phone through Quick Share, a messaging app, email or another app you choose. No account, no server.',
  'shareit.calendarBody': 'For a phone without Satchel: a calendar app can add it. On a phone with Satchel it opens in Satchel.',
  'shareit.offline': 'Works offline with Quick Share. Nothing goes to Satchel or any server.',
  'tripfile.importHint': 'Choose a .satchel file from your files to add it as a new trip.',
  'tripfile.exportHint': 'Makes a .satchel file of this trip and opens the share sheet, for Quick Share, a messaging app or your files.',

  // Settings and language.
  'journal.edit.openSettingsHint': 'Opens Satchel’s app settings.',
  'permissions.openSettingsHint': 'Opens Satchel’s app settings, where you can change this',
  'language.body': 'More languages arrive in later updates. Phone default follows your phone’s language when Satchel has it.',

  // "Files" is the iPhone app's name; Android says "your files".
  'permissions.files.limited': 'Satchel can open only some of your files. Check access in Settings, or choose a photo instead.',
  'tpolish.pdf.shareHint': 'Opens {name} in the system sheet to print, save to your files or send it',
  'ticket.filesEmptyBody': 'Add a ticket or travel document from your files or photos.',
  'ticket.chooseFileHint': 'Selects a PDF or image from your files',
  'ticket.removeBody': 'The copy saved in Satchel is deleted from this phone. The original in your files or photos is not touched.',
  'ticket.err.add': 'File wasn’t added. Satchel couldn’t read this file. Choose it again from your files or photos.',
  'ticket.missingBody': 'It may have been removed. Remove it from the booking, or add it again from your files or photos.',
  'itemEdit.attachmentsEmpty': 'No files attached yet. Add a ticket or confirmation from your files or photos.',
  'itemEdit.attachmentFromFiles': 'Choose from your files',
  'doc.addFile': 'Add copy from your files',

  // Photos fall back to the system file picker ("Files" is the iPhone app's name).
  'permissions.photos.blocked': 'Satchel can’t open your photos. Allow photo access in Settings, or attach the file from your files instead.',
  'permissions.photos.limited': 'Satchel can see only the photos you selected. Choose more in Settings, or attach the file from your files.',
  'permissions.photos.unavailable': 'Photos couldn’t open on this phone. Attach the file from your files instead.',
  'permissions.photos.fallback': 'Attach from your files instead',

  // Phone lock (Android: fingerprint, face unlock or the screen lock PIN, pattern or password).
  'permissions.faceid.title.off': 'Phone unlock is off for Satchel',
  'permissions.faceid.title.limited': 'Phone unlock is off for Satchel',
  'permissions.faceid.title.unavailable': 'No screen lock is set up',
  'permissions.faceid.blocked': 'Set up a fingerprint, face unlock or screen lock in Settings to lock the document vault.',
  'permissions.faceid.limited': 'Set up a fingerprint, face unlock or screen lock in Settings to lock the document vault.',
  'permissions.faceid.unavailable': 'Turn on a fingerprint, face unlock or screen lock in Settings to lock the document vault.',
  'permissions.faceid.ask': 'Satchel couldn’t confirm it’s you. Try again, or use your screen lock.',
  'permissions.faceid.fallback': 'Use screen lock',
  'readiness.fix.vaultHint': 'Opens your document vault. It may ask for your fingerprint, face or screen lock.',
  'stay.form.lock': 'Ask for phone unlock before showing codes',
  'stay.form.lockHint': 'Uses your fingerprint, face or screen lock when this phone has one',
  'vault.unlock.face': 'Unlock with face unlock',
  'vault.unlock.fingerprint': 'Unlock with fingerprint',
  'vault.unlockingBody': 'Use your fingerprint, face or screen lock to continue.',
  'vault.err.unlockBody': 'Your fingerprint, face or screen lock didn’t unlock the vault. Try again.',
  'vault.err.noLock': 'Phone unlock unavailable',
  'vault.err.noLockBody': 'This phone can’t lock the vault right now. Set up a fingerprint, face unlock or screen lock in Settings to protect your documents.',
  'vault.slot.none': 'Keep passport, visa and licence copies here, locked with your phone’s unlock.',
};
