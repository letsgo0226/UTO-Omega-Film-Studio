# God's Mirror: finite state/operator reflection

Offline research prototype adapted from the user's Python one-liner. Operates on a pair (state, operator); a separate mirror map can change the operator.

Each step computes new_state = operator.get(J(state), state), and new_operator = mirror.get(J(operator), operator), where J is canonical JSON. Snapshots are encoded in reversible base-257 bytes, stored in a finite history, and decoded in reverse to check restoration.

Run offline: python3 -I god_mirror/test_mirror.py -v

Example:
echo '{"state":0,"operator":{"0":1},"mirror":{},"limit":4,"accept":["1"]}' | python3 -I god_mirror/mirror.py

Safety and semantics:
- fixed only means that a pair is unchanged at a performed step; no universal fixed point, optimization, truth proof, or halting oracle is implied.
- accepted means membership in caller-defined accept strings, not external verification.
- restored means history-backed rollback to saved snapshots; the forward map may still be many-to-one.
- limit=0 yields fixed=false; exhaustion can also indicate cycling and is not a proof of nontermination.
- JSON canonicalization, integer step cap (10000), and input byte cap are included. Limit/size caps do not prove a safe runtime for arbitrary large rules.
- No Actions schedule, cloud deployment, paid API, secrets, or automatic merge.
