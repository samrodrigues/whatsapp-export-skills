---
name: whatsapp-export
description: Read a WhatsApp chat export (a .zip from "Export chat", a _chat.txt or "WhatsApp Chat with ….txt"). Use to summarise, answer questions about, or search a WhatsApp conversation; to build a dated timeline of what was said or agreed; or to pull the photos and voice messages out of the export.
---

# WhatsApp export

Every answer about the chat is **cited**: date, time and sender of the message it rests on, as `2024-04-02 18:31, Ana`. A claim with no message behind it does not go in the answer.

## 1. Convert the export

Run the reader on the file the user gave (path or upload):

```bash
npx -y whatsapp-export-reader "<export.zip or .txt>" --out chat.md
```

It handles iPhone and Android exports from phones in Latin-script languages, and archives re-zipped by Windows. If it finds no message lines, the export uses a format it does not read (non-Latin digits, or AM/PM written before the time): read the text with [format.md](format.md). Notes about the file go to stderr: read them, they say when the date order was guessed or attachments are missing.

Other outputs, same command: `--format json` (one object per message with `timestamp`, `sender`, `text`, `system`, `attachment`) for counting and filtering in code; `--format csv` for a spreadsheet.

When `npx` cannot run (no Node, no network), read the chat text directly with [format.md](format.md).

Done when `chat.md` exists, or you have the messages parsed by hand, and you have read the stderr notes.

## 2. Check the date order

WhatsApp writes dates in the phone's regional format and never says which. If the notes say the order was guessed, look for a date that settles it (a day above 12) or ask the user whether the phone writes day or month first, then rerun with `--date-order dmy` or `--date-order mdy`. An answer built on swapped days and months is wrong on every date.

## 3. Answer from the chat

Read `chat.md` (one `## YYYY-MM-DD` heading per day, one line per message). For a long chat, search it for the user's terms first, then read the days around each hit, since a reply often comes hours later or the next day.

- Quote the chat's own words for anything that matters (an amount, a date, a promise), in the chat's language, and translate after the quote when the user writes in another language.
- Voice messages appear as `[voice message: PTT-….opus]`. Their content is not in the text: say a voice message was sent at that point, and never guess what it said.
- `not in export` means the chat names a file the export does not contain (a "Without media" export, or files left out).
- Lines in italics are notices WhatsApp wrote itself (people added, encryption notices), not messages from a person.

For a **timeline** (what happened when, what was agreed, who committed to what), follow [timeline.md](timeline.md).

For **photos, voice messages or documents** to save or sort, follow [media.md](media.md).

Done when every statement in the answer carries its citation, and every voice message relevant to the question is mentioned as untranscribed.
