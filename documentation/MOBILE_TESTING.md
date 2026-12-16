# Mobile layout checks

## 16 December 2026

Tested the local application in a browser with viewport widths of 320, 375, 390, 430, 768, 1,024 and 1,440 pixels. The test used a disposable database, seeded accounts and a synthetic long announcement with an attached image.

| Screen | Result |
| --- | --- |
| Sign-in | No page overflow at 320–1,024 pixels. |
| Student feed | No page overflow at all seven widths. Recent and Saved navigation worked. |
| Announcement details | At 320 pixels, the full text scrolls inside the dialog and the image fits. The full-image link is available near the top. |
| Directory and profile | No page overflow at 320 pixels. Back-to-feed navigation worked. |
| Staff workspace | The announcement table fits at all seven widths. At 375 pixels it stacks into labelled rows. The composer and AI evaluation were checked at phone widths. |

The checks uncovered a low-contrast evaluation selector and an image placed below long announcement text. Both were corrected and checked at 320 pixels. Phone controls also received larger tap areas and 16-pixel form text.

## Physical device checks still needed

Browser viewport checks do not reproduce a phone's keyboard, touch behaviour, autofill, browser chrome or network conditions. On an Android phone and an iPhone if available, open the frontend over a trusted local network using the [presentation checklist](PRESENTATION_CHECKLIST.md). Check portrait and landscape, sign-in with the keyboard open, scrolling a long detail dialog, opening a poster, saving an announcement and returning from the directory.
