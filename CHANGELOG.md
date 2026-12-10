# Changelog

All notable changes to this project are documented here.

## [1.1.0] - Unreleased

### Added

- Package the JSON-LD partials as the Hugo Module `github.com/propertysuite-hq/realestate-jsonld`.
- Declare Hugo 0.146.0 as the minimum supported version.
- Add a clean consumer fixture that imports the module from the local checkout.
- Document module installation, version pinning, upgrades, and local partial overrides.

### Changed

- Replace copied partials in the test fixture with the actual module implementation.
- Run CI with Hugo 0.146.0 and Go 1.23.
- Preserve all three partial names and their existing interfaces.
