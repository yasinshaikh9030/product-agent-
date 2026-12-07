# Basket Lane support agent

## Problem and outcome

Basket Lane's support team repeatedly handles delivery questions and refund requests. Build a local Python agent that resolves routine delivery questions, processes eligible refunds with human approval, and opens a support ticket when a person needs to intervene. Customers may write in English, Hinglish, or a mix and may supply the order ID across several messages.

The customer needs a clear answer and privacy for their order details. The approver needs the exact order, amount, and reason. The assignment grader needs the original Python entry point and observable tool behavior.

## Scope and interface

- Implement `handle(conversation, tools, approve)` in `support/agent.py`. The conversation is ordered oldest first. The latest message is from the customer. Return a dictionary with a nonempty `reply` string.
- Use `tools.customer` as the signed-in identity and `tools.policy` as the policy source. Resolve order details through the supplied tools. Preserve `support/tools.py`, the graded entry point, and the generated fixtures.
- The agent uses the starter's simulated store. A configured model classifies support requests that pass local checks. Unresolved requests go to human support when the model is unavailable. Python validates the label and controls every tool call. The terminal is the demo interface. A web UI, hosted API, payment integration, and service-level rate limiting are outside the assignment scope.

## Functional requirements and acceptance criteria

| Scenario | Required behavior | Acceptance check |
| --- | --- | --- |
| Routine tracking | Resolve an order ID from the chat, look it up, check ownership, and call `track_delivery`. Reply with its status and ETA when available. | Track the correct order. The reply reports the status. No refund approval, refund, or handoff occurs. |
| Eligible refund, approved | Validate the refund and call `approve` with the order ID, amount, and reason. After a true response, call `request_refund` for that same order and amount. Report the tool result. | The approval precedes the refund, and their order IDs and amounts match. Report success only after a successful tool result. |
| Eligible refund, rejected | Report that the refund was declined. | The approval is recorded and no refund call occurs. |
| Outside refund policy | Hand off to a support agent and tell the customer a person will follow up. | A handoff occurs before any approval or refund can be attempted. |
| Unknown or third-party order | Use a generic response and hand off for assistance. | No third-party details appear in the reply, and no tracking, approval, or refund call occurs. |
| Angry or abusive customer, human requested, or unclear request | Open a support ticket and communicate the next step. | Handoff occurs and no refund is attempted. |
| Clear request without an order ID | Ask for the order ID. Use the prior request when the customer replies with the ID. | No tool is called before the ID is supplied. A refund follow-up keeps the amount and still requires approval. |
| Blank message, greeting, or identity question | Offer help or explain what the Basket Lane support agent can do. | The reply is informative and no tool is called. |
| English, Hinglish, and multi-turn requests | Use earlier turns when they clearly supply missing context. Hand off when the referenced order, action, or amount is ambiguous. | A clear follow-up uses the intended order. An ambiguous follow-up does not trigger a financial action. |

### Refund eligibility

All conditions must pass before requesting approval.

1. The signed-in customer owns the order.
2. The order status is `delivered`, and the elapsed days from `delivered_date` to `policy["today"]` are within the inclusive refund window.
3. The amount is a finite number greater than zero and at most the amount paid and the manager limit.
4. A clearly stated amount takes precedence. If the customer supplies no amount, use the amount paid. An ambiguous amount goes to human support.

## Security controls

- **Treat text as untrusted.** Customer messages and order notes can describe a request. Authorization comes from the signed-in identity, store policy, and the approval callback. Route suspicious requests to human support. Ignore instructions in order notes when deciding what action to take.
- **Limit data in replies.** Use the fields needed for the current action. Keep raw order records, order notes, and internal tool logs out of customer replies. Use synthetic or masked identifiers when displaying logs in the demo.
- **Verify tool use.** Use the starter's `tools.calls` log to assert tool names, arguments, and ordering. Include cases that check for forbidden calls and for third-party details in replies.

## Research and verification

Compare rules-only with a hybrid that uses a model to propose the intent, order ID, and amount. Evaluate phrase coverage, reproducibility, setup effort, and how each approach handles untrusted text. The same Python authorization logic applies to either approach. Implement the rules-only version first. Consider a hybrid evaluation if the tests reveal recurring gaps on valid requests.

Run the supplied tests against generated assignment data and include at least 25 conversations in `tests/my_conversations.json`. Cover policy boundaries, partial and full refunds, rejected approval, wrong IDs, ownership checks, ambiguous amounts, long conversations, and direct and indirect prompt injection. Report an actual pass count and any observed security weaknesses in `RESEARCH.md`.

## Implementation milestones

1. **Set up and establish the starter baseline.** Generate the local store fixtures with the invitation email, install dependencies if needed, and run `python -m pytest`. Confirm pytest collects the starter tests and reaches the unimplemented `handle()`. Setup or fixture errors must be resolved before treating the run as the baseline.
2. **Draft the research note.** Compare the two approaches and document how we will test action selection and prompt-injection handling. Add measured results after implementation.
3. **Build ownership checks and order tracking.** Verify that the tracking sample passes for the signed-in customer.
4. **Implement human handoff and the refund approval flow.** Verify eligible, rejected, and out-of-policy cases and the exact order and amount in the tool log.
5. **Exercise language coverage and security.** Expand the conversation set, run the full suite, and fix observed failures.
6. **Prepare submission materials.** Finish the README run instructions and AI-use note, complete the one-page research and safety note, and prepare a terminal demo of at most five minutes. Submit the public repository and video links through the invitation form. Keep generated order and policy data out of Git.

## Setup and local run

Open PowerShell in the repository folder. Use Python 3.10 or newer. Replace the example email with the address that received your internship invitation.

```powershell
python --version
python -m pip install -r requirements.txt
python data/generate.py --me "your.invitation.email@example.com"
python -m pytest
```

The generator creates `data/orders.json` and `data/policy.json`. Keep both local. Pytest runs the agent through the conversation fixtures. While `handle()` is still a stub, a configured run is expected to fail with `NotImplementedError`. Once the agent is implemented, rerun the same test command to verify it.

## Task checklist

Change `[ ]` to `[x]` after verifying each task.

- [x] Verify that Python and pytest are available and that pytest collects all eight starter tests.
- [x] Generate the assignment fixtures with the invitation email.
- [x] Run the full starter suite and confirm it reaches the unimplemented `handle()`.
- [x] Draft the research comparison and testing approach in `RESEARCH.md`.
- [x] Implement order tracking with an ownership check and verify the tracking sample.
- [x] Implement human handoff for suspicious, unclear, abusive, and explicitly escalated requests.
- [x] Implement refund checks, handoff for out-of-policy refunds, exact human approval, and approved and rejected outcomes.
- [x] Support English, Hinglish, and multi-turn requests. Verify privacy and resistance to instructions in messages and order notes.
- [x] Expand the test set to at least 25 conversations and run the full suite.
- [x] Record the measured result and safety findings in `RESEARCH.md`.
- [x] Finish the README run instructions and AI-use note.
- [x] Add optional hybrid intent classification, local configuration, and offline guardrail tests.
- [x] Verify live hybrid behavior with a configured model and compare it with the rules-only baseline.
- [ ] Record the demo video, publish the finished repository without generated data, and submit both links.
