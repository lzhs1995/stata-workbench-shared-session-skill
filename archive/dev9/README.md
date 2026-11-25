# Historical dev.9 candidate

This record preserves skill 0.1.0-dev.9 paired with the 0.2.0 candidate
`1e7e0412f27753da02208c82f23b9d325a504ef6`. Its compatibility remained pending.

That candidate has a confirmed Stop binding defect: the workflow reservation
keeps the HTTP request ID in its historical `runId` field, while lifecycle
`runId` becomes the distinct Terminal run ID. Comparing them directly can leave
a valid active workflow at `stop-pending-original-run`. This is a diagnosed
client contract defect; completed earlier runs remain completed.

Skill dev.10 targets the 0.2.1 successor. A fixed candidate must bind the original
request through `status.requestId`, then use the current canonical `status.runId`
for Stop. Preserve old workflows, receipts and installed bytes; never rewrite
the reservation or retry an unknown Stop to make the IDs agree. Old live or
offline results do not establish acceptance of new source/package bytes.
