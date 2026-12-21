# Print 130point result cards: eBay item id, title, price and format, as JSON lines.
import sys, json, re, time; sys.path.insert(0, ".")
import cdp
c = cdp.CDP()
JS = r"""() => {
  const out = [];
  const seen = new Set();
  for (const a of document.querySelectorAll('a[href]')) {
    const h = a.href;
    const m = h.match(/ebay\.[a-z.]+\/itm\/(?:[^\/?]+\/)?(\d{9,14})/) || h.match(/[?&](?:item|itemId|mpre)=[^&]*?(\d{11,14})/) || h.match(/(\d{12})/);
    if (!m || !/ebay|rover|130point/.test(h)) continue;
    let card = a;
    for (let i = 0; i < 7; i++) {
      if ((card.innerText || '').match(/\$[\d,]+/)) break;
      if (!card.parentElement) break;
      card = card.parentElement;
    }
    const key = m[1];
    if (seen.has(key)) continue;
    seen.add(key);
    out.push({id: key, text: (card.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 260), href: h.slice(0, 160)});
  }
  return out;
}"""
for row in c.call_js(JS):
    print(json.dumps(row))
