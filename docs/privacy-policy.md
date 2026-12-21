---
layout: default
title: Privacy Policy
---

# Privacy Policy

_Last updated: 2026-12-21_

Dark Mode for Gmail is a Chrome extension that makes Gmail on the web dark. This policy describes
what it can access and what it does with it. It is short because the extension does very little.

## The extension collects nothing

There is no account, no server, no analytics and no advertising. The extension makes no network
requests of its own and sends nothing anywhere.

## What it can access, and why

- **Gmail pages** at `mail.google.com`. It loads a style sheet that darkens the page and adds a
  class to the page that switches it on. To tell whether Gmail is already dark, it reads the page's
  text colour. It passes only that yes or no, with the on or off setting, to its own toolbar icon,
  which then explains in that tab why it is paused. To keep photos in their real colours, it checks
  whether a background picture has any text over it, without keeping that text. To keep Google's
  black icons readable, it checks whether a picture's address is one of theirs, without keeping the
  address. It never stores or sends your email, contacts or anything you type.
- **Google's account, apps and contact menus**: the account switcher and apps grid
  (`ogs.google.com`) and contact cards (`contacts.google.com`). Gmail shows these as small Google
  pages inside its own, and the extension's darkening would invert their avatars and app icons. A
  small script loads into these menus wherever they appear, on any Google site, but does nothing
  unless the menu is open inside Gmail with the dark mode on; then it turns those pictures back. It
  reads nothing from them but each picture's address and whether it has text over it, and keeps
  nothing.
- **Storage**, to remember one setting: whether the dark mode is on or off.
- **The toolbar menu**, to add two tip links to the icon's right-click menu. Choosing one opens Buy
  Me a Coffee or PayPal in a new tab.

## The things that happen outside the extension

1. **Chrome sync.** The on or off setting is saved with Chrome's sync storage. If you sign in to
   Chrome with sync turned on, Google keeps that one setting with your Google account.
2. **The Chrome Web Store.** Installing and updating the extension is a transaction between your
   browser and Google, with its own privacy policy.
3. **A tip, if you choose to leave one.** Buy Me a Coffee and PayPal handle the payment under their
   own privacy policies.
4. **An email you choose to send.** It reaches the support mailbox and is used only to answer you.

## Deleting your data

Removing the extension deletes its setting from your browser.

## Changes

If this policy changes, the date at the top changes with it, and the history of this file is public
in the repository.

## Contact

**gmaildark.support@maksforge.com**, or <https://github.com/maks-sredniawa/gmail-dark-mode/issues>
