# Reading the chat text by hand

For when `npx whatsapp-export-reader` cannot run. Unzip the export (or take the `.txt`): the chat is `_chat.txt` on iPhone, `WhatsApp Chat with <name>.txt` (in the phone's language) on Android.

A message starts with a line in one of two shapes:

```text
[05/03/2024, 14:02:11] Ana Souza: text          iPhone
05/03/2024, 14:02 - Ana Souza: text             Android
```

- Separators vary (`/`, `.`, `-`), years have two or four digits, times are 24-hour or 12-hour with AM/PM (newer iPhones put a narrow no-break space, U+202F, before PM).
- A line that does not start with a date continues the previous message.
- A line with a date and no `Name:` part is a notice from WhatsApp (people added, encryption notice). iPhone notices and attachment lines often start with U+200E, an invisible mark.

Attachments:

```text
[05/03/2024, 14:03:00] Ana Souza: <attached: 00000012-PHOTO-2024-03-05-14-03-00.jpg>    iPhone
05/03/2024, 14:03 - Ana Souza: IMG-20240305-WA0003.jpg (file attached)                  Android
```

The words around the file name are in the phone's language (`<anexado: …>`, `(Datei angehängt)`); the shape and the file extension are what identify it. `PTT-…opus` and `…-AUDIO-…opus` are voice messages. `<Media omitted>` (or its translation) means the export left the file out.

Date order: if any first field is above 12, the chat is day-first; if any second field is above 12, month-first. One such date decides for the whole chat. If none exists, ask the user.
