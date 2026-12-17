---
icon: gears
---

# Actions

{% hint style="warning" %}
Intents Connect actions are in alpha. Available actions, their inputs, and API behavior may change.
{% endhint %}

Actions are versioned workflows for common on-chain operations. Building execution requests for such operations directly requires complex details such as contract addresses, function calls, and their arguments. With an action, you only supply simpler values such as the chain, asset or amount, and Intents Connect builds the complete execution request for you.

Each action below lists its ID, version, supported chains, input fields, and JSON examples.

| Action | ID + Version | Chains | Tags | Short Description |
| --- | --- | --- | --- | --- |
| [Borrow on Aave V3](#aave-v3-borrow-v3) | `aave-v3-borrow` (v3) | `base`, `arb`, `pol` | `aave`, `borrow` | Bridge any asset into collateral on Base, Arbitrum or Polygon, supply it to Aave V3 for your EVM intermediary, borrow USDC or USDT at the variable rate and send it to a recipient. |
| [Add collateral on Aave V3](#aave-v3-supply-v1) | `aave-v3-supply` (v1) | `base`, `arb`, `pol` | `aave`, `borrow` | Bridge any asset into ETH, cbBTC or POL on Base, Arbitrum or Polygon and supply it to Aave V3 as more collateral for your EVM intermediary's position, or supply collateral it already holds. |
| [Repay on Aave V3](#aave-v3-repay-v1) | `aave-v3-repay` (v1) | `base`, `arb`, `pol` | `aave`, `borrow` | Bridge any asset into USDC or USDT on Base, Arbitrum or Polygon and repay your EVM intermediary's variable debt on Aave V3 with it, or repay with debt token it already holds. |
| [Withdraw collateral from Aave V3](#aave-v3-withdraw-v1) | `aave-v3-withdraw` (v1) | `base`, `arb`, `pol` | `aave`, `borrow` | Withdraw your EVM intermediary's collateral from Aave V3 on Base, Arbitrum or Polygon and pay it out through 1Click, as itself or as any asset, to a recipient. |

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

### Borrow on Aave V3 <a href="#aave-v3-borrow-v3" id="aave-v3-borrow-v3"></a>

id: `aave-v3-borrow`\
version: `3`\
supported chains: `base`, `arb`, `pol`

Supply collateral to Aave V3 and borrow USDC or USDT at a variable rate. The collateral and debt belong to your intermediary account. The borrowed tokens go to the recipient address you choose on the Aave market's chain.

**Inputs**

| Input | Type | How to use it |
| --- | --- | --- |
| `chain` | String, required | The Aave market. Use `base` for Base, `arb` for Arbitrum, or `pol` for Polygon. |
| `borrowAsset` | String, required | Use `USDC` on any supported chain or `USDT` on Arbitrum or Polygon. |
| `collateral` | String, required | Use `ETH` or `cbBTC` on Base, `ETH` on Arbitrum, or `POL` or `ETH` on Polygon. `ETH` means WETH on Polygon. |
| `borrowAmount` | Positive integer string, required | The amount to borrow in atomic units. Both debt tokens have six decimals, so `"1000000"` means 1 USDC or USDT. |
| `recipient` | EVM address, required | The address that receives the borrowed tokens on `chain`. |
| `amount` | Positive integer string, required | If you set `originAsset`, enter the amount to bridge in the origin token's atomic units. Otherwise, enter the amount of collateral to supply in its atomic units. |
| `originAsset` | 1Click asset ID, optional | The token to bridge into collateral. Omit it to use collateral already held by your intermediary account. |
| `slippageTolerance` | Integer, optional | Bridge slippage in basis points. Use 1–10,000 for a bridge. The default is `100` (1%). |
| `deadline` | RFC 3339 date-time, optional | The bridge quote deadline. The execution API supplies a default when omitted. |
| `dry` | Boolean, optional | Set `true` to preview fees and, when bridging, the quote at execution creation. Defaults to `false`. |
| `publicKey` | String, optional | The originating wallet's `ed25519:<base58>` public key when required, such as for TON wallets. Defaults to an empty string. |

When bridging, first preview the quote to see the minimum collateral you will receive after fees. Base the amount you borrow on that minimum and the market's loan-to-value limit. Leave room for price changes and interest. When using funds already held by your intermediary account, check that it holds the collateral amount you specify.

**Examples**

Preview bridging 5 SOL into ETH collateral on Base and borrowing 100 USDC. Replace the sample recipient with an address you control on Base.

```json
{
  "chain": "base",
  "borrowAsset": "USDC",
  "collateral": "ETH",
  "borrowAmount": "100000000",
  "recipient": "0x2222222222222222222222222222222222222222",
  "amount": "5000000000",
  "originAsset": "nep141:sol.omft.near",
  "dry": true
}
```

<details>
<summary>Borrow with cbBTC already in your intermediary account</summary>

Supply 0.001 cbBTC on Base and borrow 25 USDC.

```json
{
  "chain": "base",
  "borrowAsset": "USDC",
  "collateral": "cbBTC",
  "borrowAmount": "25000000",
  "recipient": "0x3333333333333333333333333333333333333333",
  "amount": "100000"
}
```

</details>

### Add collateral on Aave V3 <a href="#aave-v3-supply-v1" id="aave-v3-supply-v1"></a>

id: `aave-v3-supply`\
version: `1`\
supported chains: `base`, `arb`, `pol`

Add collateral to the Aave V3 position held by your intermediary account. You can bridge a token into eligible collateral or supply collateral already held by the account. Adding collateral can improve an open loan's health factor.

**Inputs**

| Input | Type | How to use it |
| --- | --- | --- |
| `chain` | String, required | The Aave market. Use `base` for Base, `arb` for Arbitrum, or `pol` for Polygon. |
| `collateral` | String, required | Use `ETH` or `cbBTC` on Base, `ETH` on Arbitrum, or `POL` or `ETH` on Polygon. `ETH` means WETH on Polygon. |
| `amount` | Positive integer string, required | Use origin-token atomic units for `EXACT_INPUT` and collateral atomic units for `EXACT_OUTPUT` or when using funds already held by the intermediary account. |
| `originAsset` | 1Click asset ID, optional | The token to bridge into collateral. Omit it to use collateral already held by your intermediary account. |
| `swapType` | String, optional | For a bridge, `EXACT_INPUT` spends the specified amount of the origin token. `EXACT_OUTPUT` requests the specified amount of collateral in the quote. Defaults to `EXACT_INPUT`. |
| `slippageTolerance` | Integer, optional | Bridge slippage in basis points. Use 1–10,000 for a bridge. The default is `100` (1%). |
| `deadline` | RFC 3339 date-time, optional | The bridge quote deadline. The execution API supplies a default when omitted. |
| `dry` | Boolean, optional | Set `true` to preview fees and, when bridging, the quote at execution creation. Defaults to `false`. |
| `publicKey` | String, optional | The originating wallet's `ed25519:<base58>` public key when required, such as for TON wallets. Defaults to an empty string. |

Choose the market where you want to add collateral. If you bridge funds, preview the quote to check how much collateral will be supplied after fees. If the intermediary account already holds the token, specify the amount you want to supply directly.

**Examples**

Preview spending 1,500 USDC on Base to add ETH collateral on Base.

```json
{
  "chain": "base",
  "collateral": "ETH",
  "amount": "1500000000",
  "originAsset": "nep141:base-0x833589fcd6edb6e08f4c7c32d4f71b54bda02913.omft.near",
  "dry": true
}
```

<details>
<summary>Supply WETH already held on Polygon</summary>

Supply 0.25 WETH on Polygon from your intermediary account's balance.

```json
{
  "chain": "pol",
  "collateral": "ETH",
  "amount": "250000000000000000"
}
```

</details>

### Repay on Aave V3 <a href="#aave-v3-repay-v1" id="aave-v3-repay-v1"></a>

id: `aave-v3-repay`\
version: `1`\
supported chains: `base`, `arb`, `pol`

Repay some or all of your intermediary account's variable-rate Aave V3 debt. You can bridge into the token you owe or use that token from the account's existing balance.

**Inputs**

| Input | Type | How to use it |
| --- | --- | --- |
| `chain` | String, required | The Aave market where you borrowed. Use `base` for Base, `arb` for Arbitrum, or `pol` for Polygon. |
| `debtAsset` | String, required | The token you owe. Use `USDC` on any supported chain or `USDT` on Arbitrum or Polygon. |
| `amount` | Positive integer string, required | Use debt-token atomic units for `EXACT_OUTPUT` or when paying from the intermediary account. Use origin-token atomic units for `EXACT_INPUT`. |
| `originAsset` | 1Click asset ID, optional | The token to bridge into the debt token. Omit it to use funds already held by your intermediary account. |
| `swapType` | String, optional | For a bridge, `EXACT_OUTPUT` requests the specified amount of the debt token in the quote. `EXACT_INPUT` spends the specified amount of the origin token. Defaults to `EXACT_OUTPUT`. |
| `slippageTolerance` | Integer, optional | Bridge slippage in basis points. Use 1–10,000 for a bridge. The default is `100` (1%). |
| `deadline` | RFC 3339 date-time, optional | The bridge quote deadline. The execution API supplies a default when omitted. |
| `dry` | Boolean, optional | Set `true` to preview fees and, when bridging, the quote at execution creation. Defaults to `false`. |
| `publicKey` | String, optional | The originating wallet's `ed25519:<base58>` public key when required, such as for TON wallets. Defaults to an empty string. |

For a full repayment, check the outstanding debt and allow for interest accrued through settlement. If you bridge, check that the quote covers that amount after fees. Aave applies at most the outstanding debt. Any excess debt tokens from the repayment stay in your intermediary account.

**Examples**

Use 0.99 USDC already held by your intermediary account to repay USDC debt on Base.

```json
{
  "chain": "base",
  "debtAsset": "USDC",
  "amount": "990000"
}
```

<details>
<summary>Preview a repayment funded with SOL</summary>

Request a quote from SOL into 500 USDT on Arbitrum. Review the fee and expected amount available to repay before proceeding.

```json
{
  "chain": "arb",
  "debtAsset": "USDT",
  "amount": "500000000",
  "originAsset": "nep141:sol.omft.near",
  "dry": true
}
```

</details>

### Withdraw collateral from Aave V3 <a href="#aave-v3-withdraw-v1" id="aave-v3-withdraw-v1"></a>

id: `aave-v3-withdraw`\
version: `1`\
supported chains: `base`, `arb`, `pol`

Withdraw collateral from your intermediary account's Aave V3 position and send it to a wallet. You can receive the collateral on its own chain or use 1Click to receive another supported asset.

**Inputs**

| Input | Type | How to use it |
| --- | --- | --- |
| `chain` | String, required | The Aave market holding your collateral. Use `base` for Base, `arb` for Arbitrum, or `pol` for Polygon. |
| `collateral` | String, required | Use `ETH` or `cbBTC` on Base, `ETH` on Arbitrum, or `POL` or `ETH` on Polygon. `ETH` means WETH on Polygon. |
| `amount` | Positive integer string, required | The amount to withdraw in the collateral's atomic units, including any execution fee taken from the payout. |
| `destinationAsset` | 1Click asset ID, optional | The token and chain you want to receive. Defaults to the withdrawn collateral on `chain`. |
| `recipient` | String, optional | The address that receives the payout. Use an address on the destination token's chain. |
| `payoutStep` | Boolean, optional | Defaults to `true` to include the payout. Set `false` if your Intents Connect SDK flow adds its own payout. |
| `slippageTolerance` | Integer, optional | Payout slippage in basis points. Use 1–10,000. The default is `100` (1%). |
| `deadline` | RFC 3339 date-time, optional | The payout quote deadline. The execution API supplies a default when omitted. |
| `dry` | Boolean, optional | Set `true` to preview the payout quote and fees at execution creation. Defaults to `false`. |
| `publicKey` | String, required for TON origin wallets, optional otherwise | Your origin wallet's public key in `ed25519:<base58>` format. Include it for both fee previews and live withdrawals from a TON wallet. Defaults to an empty string. |

Check your available collateral before choosing an amount. With debt outstanding, Aave can only release collateral if the remaining position still meets its collateral requirements. To close the position, repay the debt before withdrawing the remaining collateral. Preview the payout to see how much the recipient is expected to get after fees.

**Examples**

Withdraw 0.25 ETH from Aave V3 on Base and receive ETH at a Base address. Replace the sample address with your recipient.

```json
{
  "chain": "base",
  "collateral": "ETH",
  "amount": "250000000000000000",
  "recipient": "0x2222222222222222222222222222222222222222"
}
```

<details>
<summary>Preview withdrawing cbBTC to a Solana wallet</summary>

Withdraw 0.001 cbBTC from Aave V3 on Base and preview the payout in SOL. Replace the sample address with your Solana recipient.

```json
{
  "chain": "base",
  "collateral": "cbBTC",
  "amount": "100000",
  "destinationAsset": "nep141:sol.omft.near",
  "recipient": "9xQeWvG816bUx9EPjHmaT23yvVM2ZWbrrpZb9PusVFin",
  "dry": true
}
```

</details>
