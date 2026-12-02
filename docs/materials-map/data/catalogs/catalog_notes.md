# Catalog census: what stock-material sellers list ("think McMaster", issue #497)

Sitemaps retrieved 2026-12-02, 18:40–19:08 UTC. Classifier: [`scripts/catalog_census/classify.py`](../../scripts/catalog_census/classify.py). It runs offline on the saved sitemaps, which are not committed: `python -I scripts/catalog_census/classify.py <downloads_dir> <out_dir>`.

## Method
- Each vendor's robots.txt was read first. Only the XML sitemaps it allows were fetched: one request at a time, at least 2.5 s apart per site, with an honest User-Agent. No product pages were crawled.
- The only single pages read: Lesker's Material Deposition Chart (decodes its opaque `pgid` codes), two Strem product pages (JavaScript shells, no product text) and three McMaster landing pages via WebFetch.
- A **listing** is one URL in a vendor's sitemap. Regex rules over the slug or path assign each one a `material_class`, a `material_family` and a `form`.
  - `not in URL`: the vendor's URL scheme doesn't carry that attribute (one page per grade, or an opaque code).
  - `unknown`: the rules missed. `not a stock material`: tools, fabricated goods and service pages.
- Forms are coarse: sheet/plate (includes strip, coil, tread plate), bar (flat, square, hex), rod (round), tube/pipe, angle/channel/beam, wire, foil (includes shim, film), mesh (includes expanded metal, grating), powder, and other (sputtering targets, pellets, discs, fabric…).
- What one listing means (`unit_of_count`) differs by vendor, so compare shares within a vendor or a unit, not raw counts across vendors:
  - product page (material × shape × grade): Metal Supermarkets. Category page: Metals Depot, IMS, Ryerson, Rock West.
  - grade page: Alro. Product page (material × form): Interstate, Goodfellow. One page per compound: American Elements (AE).
  - SKU (one size): Boedeker, Professional Plastics (language copies merged), DragonPlate.
  - material × source type: Kurt J. Lesker. Catalog number (sizes merged): Strem. Category-tree node: MSC.

## robots.txt findings
- **McMaster-Carr** (fetched 19:01:49Z):
  - 13 AI crawlers, `ClaudeBot` among them (also GPTBot, CCBot, Google-Extended…), get `Disallow: /`. The header says content "may not be used to train or fine-tune artificial intelligence".
  - All other agents may crawl `/products/` and the sitemap index (`/prerenderstable/sitemapindex.xml`); `/catalog/`, orders, search, spec search and PDFs are disallowed.
  - **Verdict:** this census runs as an Anthropic model, so McMaster is off-limits to it. Nothing was counted and no sitemap was fetched. Three public landing pages under `/products/` (raw materials, metals, plastics) were each read once with Claude Code's WebFetch as a cross-check: `catalog_mcmaster_crosscheck.csv`. WebFetch sends the user agent `Claude-User` (checked 2 December 2026), which the file doesn't name, so the `User-agent: *` rules apply, and they allow `/products/`.
- **ClaudeBot `Disallow: /`, not fetched:** TAP Plastics, Midwest Steel & Aluminum, Grainger. **Interstate Plastics** names ClaudeBot, Claude-User and Claude-SearchBot and disallows only cart and query-parameter URLs.
- **Blocked or missing sitemaps:** bot wall (403) at Online Metals and Curbell (and Coremark's robots.txt itself); 404 at Speedy Metals, eplastics and Thermo Fisher's product index.
- **Opaque URLs, not classified:** US Plastic (59,055 `itemid` URLs); Sigma-Aldrich (only the sitemap index was fetched; product URLs are catalog numbers); Rock West product pages (its category pages are counted).

## Headline findings
The shares in the report and in `data/catalog_vs_tonnage.csv` and `data/catalog_forms.csv` are computed by `scripts/11_catalogs.py`. It groups carbon, alloy and tool steel together, and it leaves listings whose form is unknown or "other" out of the form shares. The figures below match its output.

1. **Metals stockists: four families make up about 90% of metal listings.** Five vendors, 671 metal listings. Each vendor is counted at its main URL level (for Metals Depot, category pages, because its item pages cover only a few categories).
   - carbon and alloy steel 46%, aluminium 22%, stainless 17%, copper alloys 11%, cast iron under 1%, everything else 2.5% (mean of the five vendors' shares)
   - Ranges by vendor: carbon and alloy steel 35–80%, aluminium 11–30%, stainless 3–26%.
   - McMaster's metals page (24,314 family-tagged products): steel 33%, stainless 28%, aluminium 23%, copper/brass/bronze 11%, other 5%.
2. **Stockist forms are structural:** sheet/plate 26%, bar 22%, tube/pipe 19%, angle/channel/beam 13%, rod 11%, mesh/grating 8%; wire and foil under 1% each (shares of the listings whose form is known).
   - At Goodfellow (research), foil is 36%, powder 24%, rod 14% and wire 13%, while sheet/plate is only 5%.
   - The bar/rod split depends on the vendor (Alro's "Bars" includes rounds), so compare bar + rod together.
3. **Plastics distributors are dominated by machinable engineering plastics, not by tonnage.**
   - Boedeker (SKU level): acetal 16%, nylon 15%, UHMW-PE 9%, G10/FR4/phenolic laminates 8%, PTFE 8%.
   - Professional Plastics (SKU level): acrylic 18%, nylon 15%, laminates 9%, acetal 8%, PVC 7%.
   - PE + PP, the two largest-tonnage plastics, are 9–35% of classified listings (Professional Plastics 9%, Boedeker 15%, Interstate 35%). High-performance polymers (PEEK, PEI, PAI, PI, PBI, PPS, PSU) are 7–15%.
   - Forms, mean of the six distributors: sheet 51%, rod 19%, tube 13%, bar 12%. Single distributors differ widely; see `data/catalog_forms.csv`.
4. **70 elements are buyable in elemental form from at least one research supplier** (Goodfellow, AE or Lesker); 65 from at least two, 50 from all three.
   - Not available as an elemental stock item: the gases (H, He, N, O, F, Ne, Cl, Ar, Kr, Xe), Br, P, Tc, Pm, and every element above Bi except Th (AE).
   - Counting compounds too, 77 elements appear in at least one research listing (Strem by catalog prefix).
5. **Metals stockists cover 6 base metals:** Fe, Al, Cu, Ni, Zn, Pb (`catalog_element_counts.csv`). McMaster's metals page lists 19 metal families, adding W, Mo, Ta, Nb, Pt, Au, Co, Ga and Sn in small numbers (2–324 products each).
6. **Research catalogs are mostly compounds.**
   - AE: 32,315 product pages; 75% chemicals (organometallics, salts, halides), 17% metals/alloys, 8% ceramics.
   - Goodfellow: 2,881 product pages; 63% metal, 16% polymer, 10% ceramic. Lesker: 277 deposition pages; 37% metals, 28% ceramics.
   - Strem: 6,714 catalog numbers. The largest prefixes are P (1,249, phosphine ligands), N (902), C, Ru and Pd.
7. **Raw materials are a sliver of an MRO catalog.** MSC: 142 of its 6,520 category-tree nodes (2.2%). McMaster shows 48,513 metal products against 23,172 plastic products (2.1 : 1).

## Known failure modes
- Listings are not tonnage or sales. Sitemaps can lag the live catalog, keep discontinued pages or leave pages out.
- Keyword misses are logged in `catalog_unknown_examples.txt`. Bare "steel" or "galvanized" counts as carbon steel. Ryerson groups copper, brass and bronze. IMS groups copper and brass; its alloy numbers split them (110 → copper).
- Some attributes are **inferred**, not read:
  - Boedeker forms come from the SKU prefix. Professional Plastics forms come from the SKU's first letter (s/r/t) and its families from a code table; 10% of its codes are unmapped.
  - Strem's element is its catalog prefix read as an atomic number. That is supported by gaps at Tc (43), Pm (61) and 84–92, but wasn't checked page by page. Prefixes 02 and 10 are left unassigned, 93–98 are product series, and `as_pure_element` is blank for Strem.
- American Elements:
  - Many pages are made to order (e.g. 29 thorium shapes), so being listed is not the same as being in stock.
  - "Pure" means the slug names only the element, with a CAS number or a form word. Isotope pages, element essays and news headlines are excluded.
  - `n_listings` counts element names only, so oxides don't count toward O.
- Lesker: 60 of 277 pages aren't linked from the chart. They are counted under the element of their `pgid` prefix (Z ≤ 83 only), with family `unknown (pgid not in chart)`.
- Goodfellow: composition tokens (ni80 cr20) count only when two appear, and "coil" counts as foil.
- Stockist `as_pure_element` is a grade-name heuristic: Al 1xxx, Cu 101/102/110, Ti grade 1–4, Ni 200/201, or an element-named family without "alloy". MSC counts category-tree nodes, not SKUs.
- The McMaster counts are what the page displayed, read through WebFetch's summarizer. The plastics page was truncated after about 100,000 characters.
