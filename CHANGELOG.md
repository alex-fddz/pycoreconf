# Changelog

## [Unreleased]

- Removed support for Python 3.9 (endo-of-life)

## [0.3.1] - 2026-12-08

### Added
- Support for `bits` data type encoding/decoding

### Changed
- SID files now use the `ietf-sid-file-extension@2026-11-12` format
  - The `sid-extensions` header flag indicates whether items have extensions
  - The top-level `key-mapping` is removed.
  - Items use `type` for types, or `keys` for list key SIDs.
- Legacy extended .sid file format is deprecated.
- Enum and bits encoding now follows RFC 9254 Sections 6.6 and 6.7

## [0.3.0] - 2026-04-29

### Added
- New serialization API
  - `encode()` and `encode_json()` (formerly `toCORECONF()`)
  - `decode()` and `decode_to_json()` (formerly `toJSON()`)
- Datastore creation API with explicit input (dict, cbor, json)
- Explicit validation method `validate_json()`
- Use Python logging (replaces print statements)
  - Deprecation warnings for legacy API
  - Configurable log levels

### Changed
- Migrated to pyproject.toml + src layout
- API naming now follows snake_case consistently
- Deprecated legacy serialization methods
- `create_datastore()` now takes Python dict (canonical)
- Validation is no longer implicit in serialization
  - Now explicitly controlled via `validate_json()`

### Fixed
- Dependency handling in config validation test

## [0.2.0] - 2026-04-15

### Added
- Datastore feature
  - Store and manipulate CORECONF configuration data
  - Use high-level abstraction with XPath-like syntax
  - Include docs and sample

### Changed
- API: `sid_files` accepts both list and single string path
- Add optional validation feature install (`yangson` dependency)

## Fixed
- JSON encoding for 64-bit numeric types (RFC 7951)
- Encoding of union subtypes with CBOR Tags (RFC 9254)

## [0.1.1] - 2026-03-20

### Added
- Configuration validation during encoding (raises error if invalid)
- Tests and improved API documentation
- `requirements.txt` for development and testing
- Required YANG modules for `validation` sample

### Changed
- Unified SID file loading and data extraction via `_collect_sid_data`

### Removed
- Deprecated SID single-data extractor functions

### Fixed
- Various bug fixes across serialization and validation

## [0.1.0] - 2026-03-17

### Added
- Full support for multiple YANG SID files
- New SID file format support (pyang update)

### Changed
- API: `sid_files` is now a list of paths
- Started codebase refactoring
- Identifier key reconstruction for `identityref`

### Fixed
- SID casting and consistency issues (pyang update)

## [0.0.6] - 2024-03-29

### Added
- Key mapping extraction from SID file
- Legacy SID files support

## [0.0.5] - 2024-06-27

### Added
- Non-recursive serialization functions

### Changed
- Human-readable CBOR output in hex
- Updated pyang compatibility

## [0.0.4] - 2023-05-4

### Added
- Initial release on PyPi
- Initial documentation and examples
- Support for `identityref`, `leafref`, `enum`, ...

### Changed
- Initial improvements and fixes

## [0.0.1] - 2023-03-16

### Added
- ModelSID and CORECONFModel core classes
  - Serialization to/from CORECONF (CBOR)
  - Basic validation support
