# Free public research workflow

## Cost rule

Use publicly accessible sources, the regular browser, and local Python/MySQL only. Do not use paid APIs, paid data providers, or paid directory access. Do not create an account or enter payment details to obtain a list. A source is not approved for automated fetching until its public access terms have been reviewed. Search-engine pages are for manual discovery only; do not scrape their results pages.

## Recommended source order

| Source | Use | Quality and limits | How to use without an API |
| --- | --- | --- | --- |
| [Nigerian Exchange listed companies](https://ngxgroup.com/exchange/trade/equities/listed-companies/) | High-confidence seed names, sectors, and company identity | Strong identity evidence, but public companies may be larger than the 50–500 employee ICP. Do not assume size or qualification. | Search or review the public directory in a browser; record the source URL and date. |
| [Nigeria BPP dataset in the OCP Data Registry](https://data.open-contracting.org/en/publication/64) | Additional organizations appearing as suppliers/parties in public procurement records | Public downloadable JSON, Excel, and CSV options are listed, with a recent 2026 data slice. Registry notes data-quality problems and publisher terms apply; repeated parties/processes mean records are not unique companies. A procurement record is not proof of wellness need or company size. | Download a public file through the page (no API key), review the BPP publisher's license and terms first, then transform only company identity rows into the project's candidate CSV. Keep the original record/source link and retrieval date. |
| [CAC Public Search](https://icrp.cac.gov.ng/public-search/) | Verify an already identified Nigerian entity | A lookup page for an entity name, RC number, or AV code, not a bulk lead list. Use only public search. Stop if a step asks for payment or a paid report. | Manually search a candidate name; save the public source URL/date and verification result. |
| [i360 Nigeria business directory](https://i360.ng/businesses) | Backup discovery for smaller or less visible firms | Broad directory with free listings, duplicates, and businesses of many sizes. Listing alone does not establish company size, legitimacy, or fit. | Use category and location filters in the regular browser, then verify candidates on their own company site. |
| [Google Search](https://www.google.com/) | Manually find public company websites, announcements, and sector lists | Discovery only; search results are not evidence. Do not assume an unrestricted/free Search API exists. | Search manually with company/industry/location terms; visit and cite the underlying source page. |
| Company-owned public websites | Research company identity, services, locations, workforce evidence, and dated announcements | Best first-party context, but claims still need a source URL and observed date. A website page may not prove current employee count. | The Stage 5 adapter fetches one homepage at a time after the host is approved and robots/access rules allow it. No paid API is involved. |

The [Manufacturers Association of Nigeria industrial directory](https://www.manufacturersnigeria.org/IndustrialDirectory) is a promising sector source, but its public page offers “Request Directory Access” and “View Member Directory.” It is not part of the free workflow until we confirm that the relevant company rows are freely viewable without login or payment.

## Workflow in this project

1. Discover candidate company names manually from NGX, permitted downloadable public records, or browser searches.
2. Record each candidate in the CSV format described in `user_guide.md`, including the page or record that supports the name. Keep the data collection date.
3. Verify the company on its official public website and use CAC public search where useful. Unknown employee counts stay unknown; do not infer them from industry, brand size, or a listing.
4. Run the Stage 5 website research only after the company's website host and access terms are approved. Save the finding with its URL and observed evidence.
5. Leave qualification for human review until owner-approved qualification rules exist. A directory entry, procurement listing, or search result is not by itself a buying signal.

## Current implementation boundary

Stage 5's research engine and one-host website adapter are implemented without a paid API. Stage 6 accepts owner-supplied candidate CSVs and can use a replaceable source provider. The project does not yet automatically download and transform NGX/BPP source files, and it has no live search provider configured. Keep this distinction visible in the dashboard and documentation until those steps are implemented and tested.
