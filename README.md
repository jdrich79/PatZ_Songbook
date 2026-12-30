# Pat Z and the Crack'ers Songbook

A free sing-along songbook for iPhone, iPad and Android that works with no service.

`index.html` is the app, `sw.js` saves it on the device, and `songs.enc` is the
passcode-protected songbook. When you change the app, raise the version in `sw.js`.

Don't put song files or the group passcode in this project without protection.

## Song codes are permanent

`codes.json` records every song's id and code (such as W3). Phones on different
versions must always agree on a code, so build the songbook only with
`tools/build.py`. It never changes a code or reuses one from a removed song.
