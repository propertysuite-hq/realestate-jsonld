# Real Estate JSON-LD — a standalone Hugo component

A small, theme-independent Hugo component that emits Schema.org JSON-LD for rental and property websites.

It provides three partials:

- `jsonld-property.html` — site/business identity and contact details.
- `jsonld-building.html` — a physical building and links to its child rental pages.
- `jsonld-unit.html` — a standalone rental, individual rental, or grouped rental offering.

The rental partial maps the canonical [Rental Property Schema v1.1.0](https://github.com/propertysuite-hq/rental-property-schema/tree/v1.1.0) content model. The component remains independent of any theme and has no runtime package dependencies.

## Install

Copy these files into your Hugo site's partials directory:

```text
layouts/_partials/seo/
├── jsonld-property.html
├── jsonld-building.html
└── jsonld-unit.html
```

## Usage

### Site/business

Call once from the base template's `<head>`:

```go-html-template
{{ partial "seo/jsonld-property.html" . }}
```

Site configuration supplies `propertyType`, `contact.phone`, and optional `contact.address` fields (`street`, `city`, `state`, `zip`, `country`). Missing contact and address fields are omitted. The default business type is `ApartmentComplex`.

### Building

Call from the layout used by a parent building page:

```go-html-template
{{ partial "seo/jsonld-building.html" . }}
```

The building is represented as a physical place, not as an offer to rent the entire building. Direct child pages are linked through `containsPlace`. Building page-bundle images are emitted as images.

The default building type is `ApartmentComplex`; set `params.buildingType` to override it.

### Rental

Call from the layout used by a rental page:

```go-html-template
{{ partial "seo/jsonld-unit.html" . }}
```

The partial reads canonical front matter fields including `seo`, `basics`, `features`, `amenities`, `parking`, `tags`, `info`, `rates`, `deposit`, `availability`, `unitLayout`, `floor`, `floorplans`, and `units`.

Set `params.unitType` to override the default Schema.org type (`Apartment`). Schema.org type configuration is separate from canonical rental front matter.

## Mapping and omission rules

- Missing optional values are omitted. The partial does not invent bedrooms, bathrooms, occupancy, descriptions, or keywords.
- Explicit `false` and `0` values are preserved.
- The visible page title maps to `name`. `seo.description` maps to `description`; tenant-facing `features` provide a fallback description when no SEO description is supplied. `seo.title` remains an HTML document-title concern and is not substituted for the visible page title.
- `basics.bedrooms` and `basics.baths` map to bedroom and bathroom properties. Bathroom totals are derived only when at least one bathroom count is supplied.
- `info.occupancy` maps to `occupancy.maxValue`; `info.pets` maps to `petsAllowed`.
- `amenities` and `parking` map to `amenityFeature`; `features` provide a fallback description; `tags` map to `keywords`.
- Each `rates` entry becomes an `Offer` with a `UnitPriceSpecification`. Currency comes from `params.currency`, defaulting to `USD`.
- `deposit` is emitted as a separate `additionalProperty`; it is never represented as a rental rate.
- Explicit availability maps to `InStock` or `OutOfStock` on rental offers. If availability is omitted, no availability value is generated.
- A grouped rental remains one rental entity. Its physical unit identifiers and count are exposed as additional properties; no individual rental entities are fabricated.
- Physical `floor` and internal `unitLayout` details are emitted as `additionalProperty` values. Floorplans are represented as `ImageObject` entries; page-bundle images are included automatically.

The partials do not implement the canonical schema's site/building/rental inheritance engine. They serialize the values available on the page being rendered; a consuming theme should resolve inherited values before calling the partial.

## Tests

The repository includes a minimal Hugo fixture site and Python assertions covering omitted values, explicit zero/false values, rates and deposits, grouped rentals, building/rental images, floorplans, currency configuration, and property-detail mappings. Run:

```sh
hugo --source tests/site --destination public
python3 tests/assert_jsonld.py tests/site/public USD
hugo --source tests/site --config hugo.yaml,hugo-eur.yaml --destination public-eur
python3 tests/assert_jsonld.py tests/site/public-eur EUR
```

The GitHub Actions workflow runs the same checks on pushes and pull requests.

For deployed sites, also validate representative output with the [Schema Markup Validator](https://validator.schema.org/) and Google's [Rich Results Test](https://search.google.com/test/rich-results).

## License

MIT — see [`LICENSE`](LICENSE).
