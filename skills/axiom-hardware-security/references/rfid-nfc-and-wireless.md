# RFID, NFC and Wireless Assessment

This skill is original AxiomEmbedded content. All transmission for this
category happens inside an approved shielded enclosure with monitoring and an
interlock. Never transmit near public infrastructure, vehicles or occupied
spaces.

## Inventory

- Contactless credential technology, frequency, protocol and credential type.
- NFC peer and reader modes, pairing flows and trust-on-first-use behavior.
- BLE, Thread, Zigbee, Wi-Fi provisioning and proprietary low-power radios.
- Test modes, factory pairing modes and debug radio commands.

## Test Design

| Surface | Positive case | Negative case | Evidence |
|---|---|---|---|
| RFID credential | Valid test card reads normally | Clone of test credential fails | capture, decision log |
| NFC pairing | Approved pairing succeeds securely | Replay or stale session fails | session trace |
| BLE pairing | Authorized pairing works | Unauthorized or legacy pairing denied | pairing log |
| Wireless update | Authorized update accepted | Unsigned or replayed frame rejected | frame trace |

## Evaluation Steps

1. Capture normal transaction and pairing behavior inside the shield.
2. Confirm session freshness, mutual authentication and credential uniqueness
   where claimed.
3. Attempt replay of a captured authorized test transaction; expected secure
   behavior is rejection due to freshness or nonce checks.
4. Attempt cloning with an approved test credential only; record whether
   uniqueness or cryptographic authentication holds.
5. Attempt unauthorized pairing or legacy pairing fallback; verify denial and
   logging.
6. Observe rate limiting and lockout behavior without exhausting the device.

## Evidence and Remediation

Record enclosure setup, permitted bands, power levels, capture hashes, test
credential identifiers and decision logs. Never retain real access credentials.
Remediate with strong mutual authentication, fresh session keys, replay
protection, disabled legacy pairing, unique per-device secrets and protected
wireless update channels. Mark the category limited if shielding or fixture
capability prevents a meaningful test.
