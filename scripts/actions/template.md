# Actions

Intents Connect actions package common workflows into a set of inputs. Choose an action to see which assets and chains it supports and examples you can adapt.

<!-- actions-list -->

## Running an action

Use the `id` and numeric `version` shown under the action heading. Pass one of the action's JSON examples as `inputs`. The response contains the execution payload in `result.execution`.

```javascript
async function resolveAction(id, version, inputs) {
  const response = await fetch(
    `https://intents-connect-api.aurora.dev/api/v1/actions/${id}/resolve`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ version, inputs }),
    },
  );

  if (!response.ok) {
    throw new Error(`Action resolution failed (${response.status}): ${await response.text()}`);
  }

  const { result } = await response.json();
  return result.execution;
}
```

## Aave V3

These actions manage the Aave V3 position held by your [intermediary account](deep-dive/intermediary-accounts.md) on Base, Arbitrum, or Polygon. Use the same originating wallet to manage an existing position.

<!-- category(Aave V3) -->

<!-- other-categories -->
