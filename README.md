# Real Estate JSON-LD — a standalone Hugo Module

A small, theme-independent Hugo Module that emits Schema.org JSON-LD for rental and property websites.

It provides three partials:

- `jsonld-property.html` — site/business identity and contact details.
- `jsonld-building.html` — a physical building and links to its child rental pages.
- `jsonld-unit.html` — a standalone rental, individual rental, or grouped rental offering.

The rental partial maps the canonical [Rental Property Schema v1.1.0](https://github.com/propertysuite-hq/rental-property-schema/tree/v1.1.0) content model. The component remains independent of any theme and has no runtime package dependencies.

## Requirements

- Hugo **0.146.0 or newer**.
- Go **1.18 or newer** and Git when managing Hugo Modules.

The module declares its minimum supported Hugo version. Hugo's default module mounts expose the partials; no custom mounts or theme-specific configuration are required.

## Install

Initialize Hugo Modules in your site if it is not already a module:

```sh
hugo mod init github.com/example/my-property-site
```

Add the component to your site's `hugo.yaml`:

```yaml
module:
  imports:
    - path: github.com/propertysuite-hq/realestate-jsonld
```

Fetch the desired release:

```sh
hugo mod get github.com/propertysuite-hq/realestate-jsonld@v1.1.0
```

Hugo records the selected module version and checksum in the site's `go.mod` and `go.sum`. Commit both files to keep builds reproducible.

## Upgrade

To upgrade to a specific release:

```sh
hugo mod get github.com/propertysuite-hq/realestate-jsonld@v1.2.0
hugo mod tidy
```

To upgrade to the latest compatible version:

```sh
hugo mod get -u github.com/propertysuite-hq/realestate-jsonld
hugo mod tidy
```

Review and commit the resulting `go.mod` and `go.sum` changes. Remove any manually copied versions of these partials from your site; local partials at the same lookup path take precedence over imported module partials.

## Usage

The partial names and call signatures are unchanged. Call the relevant partial from your site's layouts.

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

## Override a partial

Hugo's normal partial lookup rules apply. To override one partial, add a file with the same path to your site's `layouts/_partials/seo/` directory. For example, a site-local `layouts/_partials/seo/jsonld-unit.html` takes precedence over the module's version. Other imported partials continue to be used.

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

The repository includes a minimal consumer site that imports this module from the local checkout. It uses the same three partials that consumers receive; there are no copied partials in the fixture. Python assertions cover omitted values, explicit zero/false values, rates and deposits, grouped rentals, building/rental images, floorplans, currency configuration, and property-detail mappings.

Run from the repository root:

```sh
go -C tests/site mod edit -replace github.com/propertysuite-hq/realestate-jsonld=../..
hugo --source tests/site --destination public
python3 tests/assert_jsonld.py tests/site/public USD
hugo --source tests/site --config hugo.yaml,hugo-eur.yaml --destination public-eur
python3 tests/assert_jsonld.py tests/site/public-eur EUR
```

For deployed sites, also validate representative output with the [Schema Markup Validator](https://validator.schema.org/) and Google's [Rich Results Test](https://search.google.com/test/rich-results).

## License

MIT — see [`LICENSE`](LICENSE).
