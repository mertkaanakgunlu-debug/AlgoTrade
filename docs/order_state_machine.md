# Order Lifecycle State Machine

## States

1. **CREATED**: The initial state when `OrderIntent` is evaluated.
2. **RISK_APPROVED**: Validated and cleared by Risk Engine.
3. **SUBMITTED**: Order sent to execution adapter.
4. **ACKNOWLEDGED**: Received and confirmed by the exchange.
5. **PARTIALLY_FILLED**: Order partially filled by the exchange.
6. **FILLED**: Complete fill received.
7. **CANCEL_REQUESTED**: Cancel command sent to exchange, awaiting response.
8. **CANCELED**: Canceled confirmation received.
9. **REJECTED**: Order rejected by risk or exchange.
10. **EXPIRED**: Expiry condition reached.
11. **UNKNOWN**: Connection lost or state uncertain.

## State Transition Rules

An order can only transition to another state if defined in the FSM rules:

| From | To | Trigger |
|---|---|---|
| `CREATED` | `RISK_APPROVED` | Risk approved |
| `CREATED` | `REJECTED` | Risk rejected |
| `RISK_APPROVED` | `SUBMITTED` | Submitted to exchange adapter |
| `RISK_APPROVED` | `REJECTED` | Submission fail |
| `SUBMITTED` | `ACKNOWLEDGED` | Exchange confirmation (ACK) |
| `SUBMITTED` | `REJECTED` | Exchange reject (NACK) |
| `SUBMITTED` | `UNKNOWN` | Network timeout |
| `ACKNOWLEDGED` | `PARTIALLY_FILLED` | Partial fill event |
| `ACKNOWLEDGED` | `FILLED` | Full fill event |
| `ACKNOWLEDGED` | `CANCEL_REQUESTED` | User/strategy cancel request |
| `ACKNOWLEDGED` | `UNKNOWN` | Lost socket/heartbeat |
| `PARTIALLY_FILLED` | `PARTIALLY_FILLED` | More fill reports |
| `PARTIALLY_FILLED` | `FILLED` | Final fill report |
| `PARTIALLY_FILLED` | `CANCEL_REQUESTED` | Cancel remaining quantity |
| `PARTIALLY_FILLED` | `UNKNOWN` | Lost socket/heartbeat |
| `CANCEL_REQUESTED` | `CANCELED` | Cancel ACK from exchange |
| `CANCEL_REQUESTED` | `FILLED` | Full fill before cancel was executed |
| `CANCEL_REQUESTED` | `PARTIALLY_FILLED` | Partial fill before cancel was executed |
| `CANCEL_REQUESTED` | `UNKNOWN` | Lost socket/heartbeat |
| `UNKNOWN` | any terminal / ACKNOWLEDGED | Reconciled with exchange state |

## UNKNOWN State Guard

If ANY order enters the `UNKNOWN` state:
- All strategy pipelines are suspended from sending new orders.
- The OMS initiates reconciliation queries.
- No new trades are accepted until the state resolves.
