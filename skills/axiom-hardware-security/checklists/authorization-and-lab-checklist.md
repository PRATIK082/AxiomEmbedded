# Authorization and Lab Checklist (Hardware Security)

Complete before touching the target board. Keep the signed record with the
device assessment plan.

## Authorization

- [ ] Device owner and signer named; authorization document linked.
- [ ] Board, SoC, HSM/secure element, serials and firmware versions listed.
- [ ] Rules of engagement state permitted and prohibited actions.
- [ ] Rework authorization records whether probing, desoldering or chip-off is
  permitted; destructive approval and spare target recorded separately.
- [ ] Dates, window, stop contact and disclosure rules recorded.
- [ ] Evidence storage, privacy and secret destruction rules agreed.

## Scope and safety

- [ ] Work is on an authorized bench device; no field or third-party device.
- [ ] ESD protection, current-limited supply, fuse and voltage monitor ready.
- [ ] Board support and probe strain relief in place.
- [ ] Emergency stop and abort conditions posted.
- [ ] RF tests scheduled inside a shielded enclosure with an interlock.
- [ ] Glitch fixture voltage and clock envelope approved with safe abort.
- [ ] Laser or high-voltage work has a trained operator and site safety plan.

## Bench readiness

- [ ] Tool, probe, adapter and firmware versions recorded.
- [ ] Known-good firmware backup and hash created.
- [ ] Pinout and voltage levels verified before connection.
- [ ] Non-invasive baseline captured and hashed.
- [ ] HSM key ceremony and lifecycle records available if in scope.
- [ ] Evidence clock and hashes consistent across captures.

## Stop and cleanup

- [ ] Stop conditions known: smoke, heat, latch-up, unexpected reset loop,
  shield interlock violation or safety-critical symptom.
- [ ] Incident escalation path posted in the lab.
- [ ] Extracted firmware, keys and personal data stored securely and redacted.
- [ ] Temporary secret copies destroyed; boards restored and accounted for.
- [ ] Final cleanup verification recorded in the run manifest.
