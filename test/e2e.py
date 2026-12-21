# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.65.0"]
# ///
import base64
import pathlib
import sys
import tempfile

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXTENSION = ROOT / "extension"
PAGE = (ROOT / "test" / "gmail.html").read_text()
SWITCHER = """<!doctype html><html><head><style>.sprite { display: inline-block; width: 32px; height: 32px; background: url(/swatch-200-170-120.svg) }</style></head>
<body style="margin:0;background:#fff;color:#202124">
<img id="avatar" src="/swatch-200-170-120.svg" alt="" width="32" height="32"><span id="sprite" class="sprite"></span><span id="label">Account</span>
<input id="field" value="typed" style="background-image:url(/pixel.png)"><span id="dark-icon" class="sprite" style="background-image:url(https://www.gstatic.com/images/icons/material/system_gm/1x/add_black_24dp.png)"></span>
<img id="dark-img" src="https://www.gstatic.com/images/icons/material/system_gm/1x/add_black_24dp.png" alt="" width="32" height="32">
<img id="dark-sprite" class="sprite" src="/images/cleardot.gif" alt="" style="background-image:url(https://www.gstatic.com/images/icons/material/system_gm/1x/attachment_black_20dp.png)">
</body></html>"""
BLACK_ICON = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32"><rect x="8" y="8" width="16" height="16" fill="#000"/></svg>'
CLEAR = '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>'
PIXEL = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)
SWATCH = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32"><rect width="32" height="32" fill="rgb({rgb})"/></svg>'
GSTATIC = "https://www.gstatic.com/images/icons/material/system_gm/1x/"
DARK_ICONS = [
    GSTATIC + "attachment_black_20dp.png",
    GSTATIC + "arrow_drop_down_black_20dp.png",
    GSTATIC + "add_black.png",
    GSTATIC + "add-black-24dp.png",
    GSTATIC + "add_n700_24dp.png",
    GSTATIC + "keyboard_arrow_left_baseline_n900_20dp.png",
    "https://ssl.gstatic.com/ui/v1/icons/mail/gm3/1x/chevron_left_baseline_nv700_20dp.png",
    "https://fonts.gstatic.com/s/i/googlematerialicons/add/v21/black-24dp/1x/gm_add_black_24dp.png",
    "https://www.gstatic.com/images/icons/material/system_gm/2x/shopping_cart_gm_grey_24dp.png",
    "https://www.gstatic.com/images/icons/material/system/2x/more_horiz_grey600_24dp.png",
    "https://ci3.googleusercontent.com/meips/abc=s0-d-e1-ft#" + GSTATIC + "event_black_24dp.png",
]
COLOURED_ICONS = [
    GSTATIC + "star_orange700_20dp.png",
    GSTATIC + "star_purple500_20dp.png",
    GSTATIC + "check_baseline_p900_20dp.png",
    GSTATIC + "check_baseline_p700_20dp.png",
    "https://www.gstatic.com/companion/icon_assets/calendar_2026_2x.png",
]
INVERT_BACK = "invert(1) hue-rotate(180deg)"
ON = ["", "Gmail dark mode: on — click to turn off"]
OFF = ["off", "Gmail dark mode: off — click to turn on"]
GMAIL_DARK_THEME = [
    "!",
    "Gmail is using its own Dark theme, which leaves emails white. "
    "Switch Gmail to the Default theme (Settings → Themes) for a full dark mode.",
]
failures = []


def check(name, actual, expected):
    ok = actual == expected
    print(f"{'PASS' if ok else 'FAIL'} {name}" + ("" if ok else f": got {actual!r}, want {expected!r}"), flush=True)
    if not ok:
        failures.append(name)


def serve(route):
    url = route.request.url
    if url.endswith("/cleardot.gif"):
        route.fulfill(status=200, content_type="image/svg+xml", body=CLEAR)
    elif url.startswith("https://mail.google.com/mail/"):
        route.fulfill(status=200, content_type="text/html", body=PAGE)
    elif url.startswith("https://ogs.google.com/u/0/widget/"):
        route.fulfill(status=200, content_type="text/html", body=SWITCHER)
    elif "gstatic.com" in url and "black" in url:
        route.fulfill(status=200, content_type="image/svg+xml", body=BLACK_ICON)
    elif url.endswith(".png"):
        route.fulfill(status=200, content_type="image/png", body=PIXEL)
    elif "/swatch-" in url:
        rgb = url.rsplit("/swatch-", 1)[1].removesuffix(".svg").replace("-", ",")
        route.fulfill(status=200, content_type="image/svg+xml", body=SWATCH.format(rgb=rgb))
    else:
        route.abort()


with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        tempfile.mkdtemp(),
        channel="chromium",
        headless=True,
        args=[f"--disable-extensions-except={EXTENSION}", f"--load-extension={EXTENSION}"],
    )
    worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
    context.route("**/*", serve)
    page = context.new_page()
    page.goto("https://mail.google.com/mail/u/0/#inbox", wait_until="load")
    page.bring_to_front()
    tab_id = worker.evaluate("chrome.tabs.query({active: true, lastFocusedWindow: true}).then(([tab]) => tab.id)")

    def is_dark():
        return page.evaluate("document.documentElement.classList.contains('gdm-on')")

    def filter_of(selector):
        return page.evaluate(f"getComputedStyle(document.querySelector('{selector}')).filter")

    def shown_colour(selector):
        png = base64.b64encode(page.locator(selector).screenshot()).decode()
        return page.evaluate(
            """async (png) => {
                const bitmap = await createImageBitmap(await (await fetch('data:image/png;base64,' + png)).blob());
                const canvas = new OffscreenCanvas(bitmap.width, bitmap.height).getContext('2d');
                canvas.drawImage(bitmap, 0, 0);
                return Array.from(canvas.getImageData(bitmap.width >> 1, bitmap.height >> 1, 1, 1).data.slice(0, 3));
            }""",
            png,
        )

    def switcher_filters():
        frame = page.frame_locator("#switcher")
        return tuple(frame.locator(s).evaluate("el => getComputedStyle(el).filter") for s in ("#avatar", "#sprite", "#label"))

    def icons_without_filter(frame, urls, wanted):
        """Lists the icons, as an <img src> and as a sprite on cleardot.gif, whose filter is not the wanted one."""
        frame.evaluate(
            """(urls) => {
                const box = document.createElement('div');
                box.id = 'icon-names';
                for (const url of urls) {
                    const direct = new Image(20, 20);
                    direct.src = url;
                    const sprite = new Image(20, 20);
                    sprite.src = '/images/cleardot.gif';
                    sprite.style.backgroundImage = `url("${url}")`;
                    box.append(direct, sprite);
                }
                document.body.append(box);
            }""",
            urls,
        )
        page.wait_for_timeout(500)
        return frame.evaluate(
            """(wanted) => {
                const box = document.getElementById('icon-names');
                const wrong = [...box.children].filter((img) => getComputedStyle(img).filter !== wanted);
                box.remove();
                return wrong.map((img) => img.style.backgroundImage || img.src);
            }""",
            wanted,
        )

    def filter_after(frame, selector, change):
        frame.evaluate(f"(() => {{ const el = document.querySelector('{selector}'); {change} }})()")
        page.wait_for_timeout(500)
        return frame.evaluate(f"getComputedStyle(document.querySelector('{selector}')).filter")

    def text_contrast(selector, skip_left=0):
        png = base64.b64encode(page.locator(selector).screenshot()).decode()
        return page.evaluate(
            """async ([png, skipLeft]) => {
                const bitmap = await createImageBitmap(await (await fetch('data:image/png;base64,' + png)).blob());
                const canvas = new OffscreenCanvas(bitmap.width, bitmap.height).getContext('2d');
                canvas.drawImage(bitmap, 0, 0);
                const { data, width } = canvas.getImageData(0, 0, bitmap.width, bitmap.height);
                const channel = (c) => (c /= 255) <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
                const counts = new Map();
                const lums = [];
                for (let i = 0; i < data.length; i += 4) {
                    if ((i / 4) % width < skipLeft) continue;
                    const lum = 0.2126 * channel(data[i]) + 0.7152 * channel(data[i + 1]) + 0.0722 * channel(data[i + 2]);
                    lums.push(lum);
                    counts.set(lum, (counts.get(lum) || 0) + 1);
                }
                const background = [...counts].sort((a, b) => b[1] - a[1])[0][0];
                const text = lums.reduce((far, l) => (Math.abs(l - background) > Math.abs(far - background) ? l : far), background);
                const ratio = (Math.max(text, background) + 0.05) / (Math.min(text, background) + 0.05);
                return [Math.round(ratio * 10) / 10, text > background];
            }""",
            [png, skip_left],
        )

    def readable_light_on_dark(selector, skip_left=0):
        ratio, light_text = text_contrast(selector, skip_left)
        return ratio >= 4.5 and light_text or (ratio, light_text)

    def action_state(tab=None):
        details = f"{{tabId: {tab}}}" if tab else "{}"
        return worker.evaluate(f"Promise.all([chrome.action.getBadgeText({details}), chrome.action.getTitle({details})])")

    def tab_state():
        return action_state(tab_id)

    def set_gmail_theme(dark):
        page.evaluate(f"document.body.style.color = '{'rgb(232, 234, 237)' if dark else ''}'")
        page.wait_for_timeout(2500)

    def set_enabled(on):
        worker.evaluate(f"chrome.storage.sync.set({{gdmEnabled: {'true' if on else 'false'}}})")
        page.wait_for_timeout(300)

    page.wait_for_timeout(500)
    check("dark by default", is_dark(), True)
    check("page is inverted", "invert(0.92)" in filter_of("html"), True)
    check("photos are turned back", filter_of("#photo"), INVERT_BACK)
    check("background pictures are turned back", filter_of("#banner"), INVERT_BACK)
    check("a picture inside a turned-back one is left alone", filter_of("#nested"), "none")
    check("pictures set with the background shorthand are turned back once", (filter_of("#tile"), filter_of("#tile-icon")), (INVERT_BACK, "none"))
    check("pictures set with the background attribute are turned back", filter_of("#cell"), INVERT_BACK)
    check("text beside a small background picture stays light on dark", readable_light_on_dark("#bullet", skip_left=24), True)
    check("text over a background-attribute pattern stays light on dark", readable_light_on_dark("#patterned"), True)
    check("a photo set with background-size: cover is turned back with its text", (filter_of("#hero"), text_contrast("#hero")[0] >= 4.5), (INVERT_BACK, True))
    page.evaluate(
        """document.querySelector('.msg').insertAdjacentHTML('beforeend',
            '<div id="late-tile" style="width:64px;height:32px;background:url(/pixel.png)"><img id="late-icon" src="/pixel.png" width="16" height="16"></div>')"""
    )
    page.wait_for_timeout(500)
    check("a picture in a message opened later is turned back once", (filter_of("#late-tile"), filter_of("#late-icon")), (INVERT_BACK, "none"))
    check("<picture> is turned back once", (filter_of("#picture"), filter_of("#picture-img")), (INVERT_BACK, "none"))
    check("the Gmail wordmark stays inverted", filter_of("#wordmark"), "none")
    check("typed search text stays light on dark", (filter_of("#search"), readable_light_on_dark("#search")), ("none", True))
    page.locator("#editor").press_sequentially("typed text")
    page.wait_for_timeout(300)
    check("text typed in an editor stays light on dark", (filter_of("#editor"), readable_light_on_dark("#editor")), ("none", True))
    for icon in ("#paperclip", "#add-on", "#black-icon"):
        check(f"the black icon {icon} shows light on dark", readable_light_on_dark(icon), True)
    check("a coloured Google icon is turned back", filter_of("#calendar"), INVERT_BACK)
    check("fields and black icons in Google's menus are left inverted", tuple(page.frame_locator("#switcher").locator(s).evaluate("el => getComputedStyle(el).filter") for s in ("#field", "#dark-icon")), ("none", "none"))
    check("a coloured sprite on a clear image is turned back", filter_of("#star"), INVERT_BACK)
    for icon in ("#dark-icon", "#dark-img", "#dark-sprite"):
        check(f"the black icon {icon} in Google's menus shows light on dark", readable_light_on_dark(f"#switcher >> internal:control=enter-frame >> {icon}"), True)
    menu = next(f for f in page.frames if f.url.startswith("https://ogs.google.com/"))
    for place, frame in (("Gmail", page.main_frame), ("Google's menus", menu)):
        check(f"one-colour icon names in {place} are left inverted", icons_without_filter(frame, DARK_ICONS, "none"), [])
        check(f"coloured icon names in {place} are turned back", icons_without_filter(frame, COLOURED_ICONS, INVERT_BACK), [])
    unstarred = filter_after(page.main_frame, "#star", "el.classList.remove('starred')")
    starred = filter_after(page.main_frame, "#star", "el.classList.add('starred')")
    check("a sprite that changes in place is judged again", (unstarred, starred), ("none", INVERT_BACK))
    coloured = filter_after(menu, "#dark-img", f"el.src = '{COLOURED_ICONS[0]}'")
    dark = filter_after(menu, "#dark-img", f"el.src = '{DARK_ICONS[0]}'")
    check("a menu icon that changes in place is judged again", (coloured, dark), (INVERT_BACK, "none"))
    tan = shown_colour("#tan")
    check("an everyday colour in a photo stays close", max(abs(a - b) for a, b in zip(tan, (200, 170, 120))) <= 16, True)
    r, g, b = shown_colour("#red")
    check("a strong red in a photo stays red", r - max(g, b) >= 60, True)
    check("the toolbar icon says it is on", action_state(), ON)
    check("pictures in Google's account and apps menus are turned back", switcher_filters(), (INVERT_BACK, INVERT_BACK, "none"))
    avatar = shown_colour("#switcher >> internal:control=enter-frame >> #avatar")
    check("an avatar in Google's account menu keeps its colour", max(abs(a - b) for a, b in zip(avatar, (200, 170, 120))) <= 16, True)

    page.emulate_media(media="print")
    check("printing is not inverted", (filter_of("html"), filter_of("#photo")), ("none", "none"))
    page.emulate_media(media="screen")
    page.emulate_media(forced_colors="active")
    check("high-contrast mode is not inverted", (filter_of("html"), filter_of("#photo")), ("none", "none"))
    page.emulate_media(forced_colors="none")
    check("screen colours come back after print and high contrast", "invert(0.92)" in filter_of("html"), True)

    set_enabled(False)
    check("toggling off restores Gmail", (is_dark(), filter_of("html")), (False, "none"))
    check("the toolbar icon follows a setting changed elsewhere", action_state(), OFF)
    check("toggling off restores Google's menus", switcher_filters(), ("none", "none", "none"))
    check("toggling off restores the icons", tuple(filter_of(s) for s in ("#star", "#paperclip", "#black-icon", "#calendar")), ("none",) * 4)
    set_enabled(True)
    check("toggling on darkens again", is_dark(), True)

    set_gmail_theme(dark=True)
    check("stays off while Gmail's own Dark theme is on", is_dark(), False)
    check("Google's menus stay as they are under Gmail's own Dark theme", switcher_filters(), ("none", "none", "none"))
    warned = tab_state()
    check("the tab's icon explains Gmail's Dark theme, other tabs keep the global icon", (warned, action_state()), (GMAIL_DARK_THEME, ON))
    set_gmail_theme(dark=False)
    check("comes back when Gmail turns light again", is_dark(), True)
    check("Google's menus follow when Gmail turns light again", switcher_filters()[0], INVERT_BACK)
    check("the tab's icon goes back to the global one when Gmail turns light", (warned, tab_state()), (GMAIL_DARK_THEME, ON))

    set_enabled(False)
    set_gmail_theme(dark=True)
    off_while_dark = tab_state()
    set_enabled(True)
    on_while_dark = tab_state()
    set_enabled(False)
    check("the off badge wins over Gmail's Dark theme", (off_while_dark, on_while_dark, tab_state()), (OFF, GMAIL_DARK_THEME, OFF))
    set_enabled(True)
    set_gmail_theme(dark=False)

    set_enabled(False)
    page.reload(wait_until="load")
    page.wait_for_timeout(500)
    check("the off setting survives a reload", is_dark(), False)
    check("Google's menus stay off after a reload with the setting off", switcher_filters(), ("none", "none", "none"))
    set_enabled(True)

    outside = context.new_page()
    outside.goto("https://ogs.google.com/u/0/widget/account", wait_until="load")
    outside.wait_for_timeout(500)
    check("Google's menus outside Gmail are left alone", outside.evaluate("getComputedStyle(document.querySelector('#avatar')).filter"), "none")

    context.close()

sys.exit(1 if failures else 0)
