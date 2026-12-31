# TrolleyMuse

TrolleyMuse is a conversational shopping assistant that helps users discover products, compare options, and manage their shopping through natural conversation.

I'm building this project to explore how AI agents handle multi-turn conversations, maintain context, and interact with real business systems.

## The first conversation

Here's the exchange I want to get working first.

> **Shopper:** Show me wireless headphones under ₹5,000.
>
> **TrolleyMuse:** I found three pairs. The Drift costs ₹3,200, the Echo costs ₹4,100 and the Solo costs ₹4,800.
>
> **Shopper:** Compare the first two.

The shopper means the Drift and the Echo. Suppose the Solo goes on sale and moves to the top of the search results. A fresh search might put the Solo and the Drift first. To compare the two models the shopper actually saw first, TrolleyMuse will save the product IDs in the order it displayed them and use the first two IDs to look up the latest details.

## Where I'm starting

The first version will use FastAPI, PostgreSQL and a small sample catalog. I'll write the tool-calling loop in Python so I can follow each decision the model makes and test it against a few sample conversations.

Once search and comparisons work, I'll add cart updates and a simulated checkout that asks for confirmation before placing an order.