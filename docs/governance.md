# Governance

MVP-01 Phase 0 derives permissions from two approval gates.

Gate A controls F3 intake actions such as download, inspection and conversion.
Gate B controls F3 model-development actions such as training, partitioning,
baseline fitting, preprocessing and publishing derivatives. Gate B depends on a
valid Gate A.

Fail-closed behavior means missing state, invalid approval metadata, unreadable
approval records or checksum mismatches deny the operation. Permission checks
append audit events with the operation, decision, gate evaluated, state checksum,
operator, caller and denial reason.

Artifact control classes are unrestricted, Gate-A controlled, Gate-B controlled,
quarantined and prohibited. Phase 0 computations accept only synthetic
unrestricted artifacts.
