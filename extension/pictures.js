const TEXT_FIELD =
  'input:not([type="hidden"], [type="checkbox"], [type="radio"]), textarea, select, [contenteditable=""], [contenteditable="true"]';
// Google names its one-colour icons after their colour, e.g. attachment_black_20dp.png or black-24dp/.
const DARK_ICON = /gstatic\.com\/.*[-_/](black|gr[ae]y\d*|nv?\d{3})[-_.]/i;

function hasText(el) {
  if (el.matches(TEXT_FIELD) || el.querySelector(TEXT_FIELD)) return true;
  const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) if (walker.currentNode.data.trim()) return true;
  return false;
}

function isPicture(el) {
  const { backgroundImage, backgroundSize } = getComputedStyle(el);
  if (DARK_ICON.test(backgroundImage)) return false;
  return backgroundImage.includes('url(') && (backgroundSize === 'cover' || !hasText(el));
}

function isDarkIcon(img) {
  return DARK_ICON.test(img.currentSrc || img.src) || DARK_ICON.test(getComputedStyle(img).backgroundImage);
}

function markDarkIcons() {
  for (const img of document.images) img.classList.toggle('gdm-dark-icon', isDarkIcon(img));
}

function watchPictures(onChange) {
  new MutationObserver(onChange).observe(document.documentElement, {
    childList: true,
    subtree: true,
    attributes: true,
    attributeFilter: ['class', 'src'],
  });
}
