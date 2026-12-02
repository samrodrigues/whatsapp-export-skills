# Media

The export's photos, voice messages (`.opus`), videos and documents sit next to the chat text in the `.zip`. The chat line that sent each one gives its sender and time.

1. Extract the files and the messages that reference them:

   ```bash
   npx -y whatsapp-export-reader "<export.zip>" --format json --out chat.json --media ./media
   ```

2. Each message with an `attachment` gives `name` (the file in `./media`), `kind` (`image`, `voice`, `video`, `document`, `sticker`, `contact`, `audio`, `other`), `inExport`, plus the message's `timestamp` and `sender`.
3. Do what the user asked with them. The usual requests:
   - **Sort into folders** by kind, by sender or by month: move each file from `./media` to `<kind>/` or `<sender>/` or `YYYY-MM/`, using the message's fields.
   - **An index** of the files: a CSV with `file, kind, sender, sent_at, caption`, where caption is the message's `text`.
   - **Only some files** (photos from March, Ana's documents): filter `chat.json` first, then copy those.
4. Report the files the chat names with `inExport: false`: they were not in the export, and no command can recover them from it.

Voice messages are audio. To get their words, run a speech-to-text tool on the `.opus` files and place each transcript at its message's timestamp.

Done when every file the request covers is where the user asked, and the missing ones are listed.
