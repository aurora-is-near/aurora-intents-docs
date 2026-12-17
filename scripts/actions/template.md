---
icon: gears
---

# Actions

{% hint style="warning" %}
Intents Connect actions are in alpha. Available actions, their inputs, and API behavior may change.
{% endhint %}

Actions are versioned workflows for common on-chain operations. Building execution requests for such operations directly requires complex details such as contract addresses, function calls, and their arguments. With an action, you only supply simpler values such as the chain, asset or amount, and Intents Connect builds the complete execution request for you.

Each action below lists its ID, version, supported chains, input fields, and JSON examples.

<!-- actions-list -->

## How to use an action

1. **Build the JSON body.** Set `version` to the action's numeric version. Fill the `inputs` object using the action's input table and JSON examples below.
2. **Send the request.** Use `Content-Type: application/json`. Replace `{id}` with the action ID and `{wallet}` with the originating wallet. Include `x-api-key` when creating a quote-backed execution.
   - `POST /api/v1/actions/{id}/resolve` returns `result.execution`. POST that object as the body to `/api/v1/executions/{wallet}` if it contains `quote`, or to `/api/v1/executions/{wallet}/steps` otherwise.
   - `POST /api/v1/actions/{id}/resolve-and-run/{wallet}` prepares the execution in one request.
3. **Use the execution response.** A dry run returns an estimate (`200 OK`). For a prepared execution (`201 Created`), sign the message in `result.details.payload` and send the signature and `executionId` to `POST /api/v1/executions/{wallet}/submit`. See the [signing guide](developer-guides/submit-signing.md).

### Example: resolve a repayment

Build an execution request to repay 0.99 USDC on Base using funds already in your intermediary account.

```http
POST /api/v1/actions/aave-v3-repay/resolve
Content-Type: application/json

{
  "version": 1,
  "inputs": {
    "chain": "base",
    "debtAsset": "USDC",
    "amount": "990000"
  }
}
```

The `200 OK` response contains the execution body in `result.execution`. This excerpt omits the generated steps.

```json
{
  "result": {
    "actionId": "aave-v3-repay",
    "version": 1,
    "executionChain": "base",
    "execution": {
      "type": "evm",
      "destinationAsset": "nep141:base-0x833589fcd6edb6e08f4c7c32d4f71b54bda02913.omft.near"
    }
  }
}
```

To create the execution, send the full `result.execution` object to `POST /api/v1/executions/{wallet}/steps` as the JSON body.

## Aave V3

These actions manage the Aave V3 position held by your [intermediary account](deep-dive/intermediary-accounts.md) on Base, Arbitrum, or Polygon. Use the same originating wallet to manage an existing position.

<!-- category(Aave V3) -->

<!-- other-categories -->
