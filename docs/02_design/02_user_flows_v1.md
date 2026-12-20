# 02 User flows (v1)

Two entry points: the **weekly WhatsApp alert** (most users, no effort) and the **web app** (anyone wanting detail). Paste the diagrams into mermaid.live, or view them on GitHub, which renders them automatically.

## Flow A: restaurant owner via WhatsApp (primary)
```mermaid
flowchart TD
  A[Monday 09:00: weekly forecast refresh] --> B[Rakesh copies whatsapp_message.txt<br>into the WhatsApp Business broadcast]
  B --> C[Dhaba owner reads: Onion likely rising,<br>next week Rs 32-34/kg]
  C --> D{Can store more?}
  D -- yes --> E[Buys 2 weeks of onion now]
  D -- no --> F[Buys usual quantity]
  C --> G[Taps app link for the daily view]
  E & F --> H[Next Monday: reply 1-5<br>'did this help?']
```

## Flow B: household in the web app
```mermaid
flowchart TD
  A[Opens link on phone] --> B[Picks vegetable: Tomato]
  B --> C[Picks 'Household / student']
  C --> D[Sees latest shop price, next week, in 4 weeks<br>+ plain signal]
  D --> E{Trusts it?}
  E -- unsure --> F[Opens 'How accurate is this?']
  F --> D
  E -- yes --> G[Decides: buy a bigger bag now or wait]
  D --> H[Optional: Give feedback button]
```

## Flow C: weekly upkeep by the owner (15 minutes)
```mermaid
flowchart LR
  A[GitHub Action runs Monday] --> B{Run succeeded?}
  B -- yes --> C[App shows new 'last updated' date]
  C --> D[Copy message, send broadcast]
  B -- no --> E[GitHub emails failure] --> F[Run pipeline locally<br>or download CSV by hand]
  F --> C
```

## Screens (v1)
1. **Home / forecast** (single page): selectors → headline numbers → signal → chart → table → accuracy → about.
2. Empty state: "No forecasts yet": shown only before the first pipeline run.
3. Demo-mode banner: shown whenever data is synthetic.
