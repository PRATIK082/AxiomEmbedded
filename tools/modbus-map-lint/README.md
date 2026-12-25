# modbus-map-lint

Optional toolpack for Modbus register-map lifecycle work
(`axiom-modbus-register-map-lifecycle`).

- Purpose: lint register maps for overlapping addresses, bad alignment and
  register/version drift before they reach a device.
- No pip dependency is bundled; the checker is an external CLI.
- Facets: `industrial` domain, `mcu`/`mpu` platforms.
