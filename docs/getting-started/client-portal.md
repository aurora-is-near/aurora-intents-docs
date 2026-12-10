---
icon: chart-area
---

# Client Portal

The Aurora Intents Client Portal gives your organization a single place to manage and monitor your Aurora Intents integrations.

Use the portal to:

* Monitor swap volume, transactions, and fees
* View organization and user analytics
* Create and manage API keys
* Manage organization members
* Review configuration changes in the audit log
* Connect AI assistants such as Claude and ChatGPT to ask questions about your swap data

The portal is scoped to your organization, so the information you see is limited to your own integrations and API keys.

> To access the Client Portal, sign in using your organization account at [https://portal.intents.aurora.dev/](https://portal.intents.aurora.dev/).

### Home

The **Home** page provides a high-level view of activity across your organization's integrations.

The dashboard shows:

* **Total volume** — total transaction volume for the selected period
* **Total swaps** — number of completed swaps
* **Fees earned** — fees generated during the period
* **Active keys** — number of active API keys

The charts below the summary show how volume, fees, and transaction count changed over time.

By default, the dashboard displays activity from the last 30 days.

<figure><img src="../.gitbook/assets/Screenshot 2026-09-04 at 15.14.24.png" alt=""><figcaption></figcaption></figure>

#### Deposit health

Deposit monitoring is being added to the Client Portal as a separate feature. When available, this section will provide information about the status of deposits associated with your organization.

### Analytics

Open **Analytics** to explore your integration activity in more detail.

#### Overview

The **Overview** tab shows aggregate metrics for your organization, including:

* Total volume
* Total swaps
* Fees earned
* Active API keys
* Volume over time
* Fees earned over time
* Transaction count

The **Volume by API key** section shows the activity associated with each API key. This can help distinguish production traffic from development, QA, or other integrations.

Use the date selector to change the reporting period.

Select **Download CSV** to export analytics data.

<figure><img src="../.gitbook/assets/Screenshot 2026-09-04 at 15.15.26.png" alt=""><figcaption></figcaption></figure>

#### User analytics

The **User analytics** tab provides wallet-level usage metrics.

Available metrics include:

* **Unique wallets** — wallets that swapped during the selected period
* **New wallets** — wallets first seen during the period
* **Returning wallets** — previously active wallets that returned
* **30-day retention** — new wallets from the previous period that swapped again
* **Average transaction value**
* **Median transaction value**
* **Average swaps per wallet**
* **Repeat swap rate** — wallets that completed two or more swaps during the period

The **New vs. returning wallets** chart shows how acquisition and repeat usage change over time.

You can also inspect usage by origin and destination chain or asset.

<figure><img src="../.gitbook/assets/Screenshot 2026-09-04 at 15.16.14.png" alt=""><figcaption></figcaption></figure>

### API keys

Open **API keys** to manage the credentials your integrations use.

The API key list shows each key's:

* Name
* Masked key value
* Status
* Creation date

Select **Create API key** to create another key.

Open an existing key to view its configuration and configure its fee rules.

We recommend using separate API keys for production, development, QA, or separate applications. This makes analytics easier to understand and lets you manage each integration independently.

<figure><img src="../.gitbook/assets/Screenshot 2026-09-04 at 15.17.46.png" alt=""><figcaption></figcaption></figure>

### Organization

Open **Organization** to view and manage your organization account.

The page shows your organization profile and its members.

Members are displayed with their:

* Email address
* Role
* Account status

Organization administrators can use **Invite member** to add another team member.

If you need help with onboarding, fee configuration, or your integration, select **Contact Aurora team**.

<figure><img src="../.gitbook/assets/Screenshot 2026-09-04 at 15.18.54.png" alt=""><figcaption></figcaption></figure>

### Audit log

The **Audit log** records changes made to your organization's configuration.

Each entry includes:

* Time of the change
* Actor
* Operation
* Affected resource
* Change details

Recorded operations can include changes to API keys and organization membership.

Select **View** on an entry to inspect the recorded change.

The audit log is useful when investigating configuration changes or determining who modified an integration.

<figure><img src="../.gitbook/assets/Screenshot 2026-09-04 at 15.21.03.png" alt=""><figcaption></figcaption></figure>

### AI assistants

Open **AI assistants** to connect Claude, ChatGPT, or Claude Code to your organization's swap data. Once connected, you can ask questions in plain English about volume, fees, routes, and reports, or request CSV extracts.

The connection is read-only, and the assistant sees the same data you see in the Client Portal.

Select the tab for the assistant you use and follow the steps below.

#### Claude

Works on claude.ai, Claude Desktop, and Cowork.

1. Select **Add to Claude**. Claude opens with the connector details filled in.
2. In Claude, select **Add**, then **Connect**. Sign in to the Client Portal and select **Allow**.
3. Recommended: select **Download skill (.zip)** and upload the file in Claude under **Settings → Capabilities → Skills**. The skill teaches Claude what volume and fees mean, how the API, PDA, and Intents Connect products differ, and how to build reports.

On Team and Enterprise plans, an owner can add the connector once for everyone. Each person still signs in with their own account.

#### ChatGPT

1. Select **Copy URL & open ChatGPT**.
2.  In ChatGPT, select **+** and choose **Create custom MCP server**. Name it `Aurora Intents Data`, paste the URL, and choose **OAuth**. Leave the client ID and secret empty.

    ```
    https://intents-api.aurora.dev/mcp
    ```
3. ChatGPT sends you to the Client Portal to sign in. Select **Allow**.
4. Business, Enterprise, and Edu only: select **Download skill (.zip)** and upload the file in ChatGPT under **Plugins → Skills → Upload from your computer**.
5. In a new chat, pick **Aurora Intents Data** from the **+** menu.

If **Create custom MCP server** is not available, turn on **Developer mode** in ChatGPT's security settings. On Business, Enterprise, and Edu workspaces, an admin adds the server once and publishes it.

Personal plans do not support skills. ChatGPT still answers without the skill, but knows less about building reports.

#### Claude Code

1.  Install the plugin:

    ```
    /plugin marketplace add aurora-is-near/intents-data-plugin
    /plugin install intents-data@aurora-intents-data
    ```

    Then run `/reload-plugins`. The plugin includes both the connector and the skill.
2. Run `/mcp`, select `intents-data`, and press Enter. Sign in to the Client Portal and select **Allow**.

#### Ask a question

After connecting, ask the assistant about your integration, for example:

* "What was the volume of <$5 transactions on Tron in the last 10 hours?"
* "Give me last week's report with a daily chart."
* "Weekly volume per API key for November as a chart."
* "Top 10 routes by volume over the last 30 days."
* "How much came through persistent deposit addresses, the API, and Intents Connect last month?"
* "Refund rate per integration this month. Is anyone unusually high?"
* "How many recipients were new last week?"
* "Export the top 100 wallets by volume in Q4 as a CSV for the CRM."
* "What happened to the swap involving deposit address `…`?"
* "Show my revenue from yesterday, split by API key."

#### Connected apps

The **Connected apps** table lists the apps that have been authorised to read your data, with the date each one was connected and when it was last used.

Select **Disconnect** to revoke an app's access.

### Next steps

After setting up your organization and API keys, continue with the documentation for the Aurora Intents product you are integrating:

* **Intents Swap** — add cross-chain swaps to your application
* **Intents Deposits** — accept deposits from supported chains
* **Intents Connect** — build custom cross-chain execution flows
