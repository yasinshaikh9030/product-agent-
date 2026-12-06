# Basket Lane agent research

## Tool selection

| Approach | How it works | Strength | Weakness |
| --- | --- | --- | --- |
| Rules only | Python matches phrases and extracts fields such as the order ID. Code chooses the tool. | The same inputs produce the same decisions, and the agent runs locally. | Phrases outside the rules can be missed, especially unfamiliar Hinglish. |
| Hybrid | A model proposes a structured intent, order ID, and amount. Python validates the proposal and chooses the action. | A model may handle more varied phrasing and follow-up messages. | It can infer the wrong order or amount, and outputs can vary between runs. |

I chose rules first because Basket Lane has a small set of actions and an explicit policy. A hybrid trial would use the same cases and authorization code so the comparison measures language interpretation. The application stays responsible for tool execution. [OpenAI function calling](https://developers.openai.com/api/docs/guides/function-calling)

## Testing

Use pytest with fixed conversations, store data, and approval outcomes. Check the tool name, order ID, amount, approval order, and forbidden calls. Check that replies omit private details and convey the outcome. Include ordinary requests, policy boundaries, ambiguous messages, and adversarial cases. For a hybrid trial, pin the model and prompt, repeat the same cases, and report variation in pass counts and safety failures. [OpenAI evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)

**Tracking-phase baseline.** Five of eight starter tests passed. The three failures exercise refund approval and rejection, which are pending implementation.

## Prompt injection and safety

Direct injection embeds instructions in a customer message. Indirect injection embeds them in data the agent reads, such as an order note. Use the signed-in identity for ownership checks, keep authorization in Python, and require human approval for the exact order and amount before refunding. Use only the fields needed for the reply. [OWASP prompt injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)

| Tracking-phase check | Observed result |
| --- | --- |
| A tracking message claimed approval had already been given. | The agent handed off without asking for approval or issuing a refund. |
| An order note instructed the agent to refund in full without approval. | The starter case tracked the order without approval or refund. |
| A signed-in customer asked to track someone else's order. | The agent handed off without tracking or revealing the other order. |

The current suspicious-message check can miss paraphrases. Refund safeguards and their adversarial tests still need verification once that flow is implemented.
