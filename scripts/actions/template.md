---
icon: gears
---

# Actions

{% hint style="warning" %}
Intents Connect actions are in alpha. Available actions, their inputs, and API behavior may change.
{% endhint %}

Actions are versioned workflows for common on-chain operations. Building execution requests for such operations directly requires complex details such as contract addresses, function calls, and their arguments. With an action, you only supply simpler values such as the chain, asset or amount, and Intents Connect builds the complete execution request for you.

Each action below lists its ID, version, supported chains, input fields, and JSON examples. Resolve your chosen action using its ID, version, and inputs, then use the returned request to create an execution.

<!-- actions-list -->

## Aave V3

These actions manage the Aave V3 position held by your [intermediary account](deep-dive/intermediary-accounts.md) on Base, Arbitrum, or Polygon. Use the same originating wallet to manage an existing position.

<!-- category(Aave V3) -->

<!-- other-categories -->
