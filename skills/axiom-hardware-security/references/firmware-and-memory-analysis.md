# Firmware and Memory Analysis

This skill is original AxiomEmbedded content. Use it for non-destructive
firmware and memory inspection on authorized bench targets. Confirm interface
voltages, pinout and tooling with the board owner before connecting anything.

## Evidence Preparation

- Photograph board revision, labels and probe points.
- Record firmware versions, release notes and SHA-256 hashes.
- Capture boot logs with serial settings verified from board documentation.
- Confirm the lifecycle state and debug authentication method.
- Prepare a clean workstation, write blocker where applicable and a labeled
  evidence directory.

## Memory Interface Review

1. Identify memory part numbers, bus width and package type.
2. Check documented readout protection, sector locks and write protection.
3. Use test points or an approved socket; avoid hot-plugging powered buses.
4. Capture a baseline dump or metadata read where authorized and record the
   hash before any analysis.
5. Compare protected regions against the protection claims. An unexpected
   readable region is a finding, not a reason to extract more data than the
   test requires.
6. Store dumps encrypted or access-controlled and redact credentials in
   reports.

## Firmware Analysis Workflow

- Run image identification and entropy checks to locate partitions.
- Record header, version, signature block and rollback counter fields.
- Review bootloader and update-client behavior for signature verification,
  version comparison, failure handling and recovery.
- Inspect debug policy: straps, fuses, lifecycle state checks and unlock flow.
- Review credential and key handling: hardcoded secrets, shared test keys,
  weak derivation, logging of sensitive values and unencrypted storage.
- Check diagnostic and factory commands left reachable in production images.
- Use static review before dynamic execution; follow isolated execution rules
  for any untrusted image.

## Boot and Update Verification

| Claim | Positive check | Negative check | Evidence |
|---|---|---|---|
| Secure boot | Valid signed image boots | Modified signature rejected | boot log, hash |
| Anti-rollback | Current counter accepts update | Older signed image rejected | counter trace |
| Recovery | Recovery restores known-good image | Corrupted update leaves device recoverable | recovery log |
| Debug lock | Provisioned state denies debug | Unlock attempt is denied and logged | lifecycle trace |

## Reporting Notes

Record firmware hashes, tool versions and memory interface settings. Describe
findings in terms of protection claims and impact rather than dumping raw
contents. Include remediation guidance such as enabling readout protection,
burning lifecycle fuses, removing test keys, tightening update verification
and protecting logs. Retest with a clean board when practical.
