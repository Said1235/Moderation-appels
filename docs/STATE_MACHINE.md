# State machine

```
            record_moderation_action (moderator)
                         │
                 ┌───────▼────────┐  close_unappealed_case (anyone, now > deadline)   ┌──────────────────┐
                 │ ACTION_RECORDED├──────────────────────────────────────────────────►│ UNAPPEALED_CLOSED│
                 └───────┬────────┘                                                   └──────────────────┘
        submit_appeal (subject, now ≤ deadline)
                 ┌───────▼────────┐  resolve_appeal (anyone, valid bundle, consensus)
                 │APPEAL_SUBMITTED├──┬──────────► ACTION_UPHELD
                 └────────────────┘  ├──────────► ACTION_REVERSED
   (any failure: stays here)         ├──────────► ACTION_MODIFIED
                                     └──────────► APPEAL_INDETERMINATE
```
Terminal: ACTION_UPHELD, ACTION_REVERSED, ACTION_MODIFIED, APPEAL_INDETERMINATE, UNAPPEALED_CLOSED. APPEAL_INDETERMINATE is terminal (one appeal per case); it is NOT an upheld action.

| State \ Operation | submit_appeal | resolve_appeal | close_unappealed_case |
|---|---|---|---|
| ACTION_RECORDED | subject, now≤deadline → APPEAL_SUBMITTED; else `APPEAL_WINDOW_CLOSED`/`NOT_SUBJECT` | `NOT_APPEALED` | now>deadline → UNAPPEALED_CLOSED; else `APPEAL_WINDOW_OPEN` |
| APPEAL_SUBMITTED | `INVALID_STATE` | bundle ok + consensus → terminal; else revert, unchanged | `INVALID_STATE` |
| any terminal | `INVALID_STATE` | `INVALID_STATE` | `INVALID_STATE` |

Deadline: appeal allowed iff `now ≤ appeal_deadline`; closure allowed iff `now > appeal_deadline`; exactly one of the two holds at any instant.

## Authorization matrix
| Operation | Who | Effect |
|---|---|---|
| publish_policy, set_appeal_window, add/remove_moderator, transfer_ownership | owner | config |
| accept_ownership | pending owner | owner changes |
| record_moderation_action | moderator (owner is NOT implicitly one; may register itself) | new case |
| submit_appeal | case subject only (≠ moderator) | commitment stored |
| resolve_appeal, close_unappealed_case | anyone (pure relayer; cannot affect the verdict) | terminal state |
There is no owner method that sets a verdict.
