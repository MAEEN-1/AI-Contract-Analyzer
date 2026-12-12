# Mahmoud — Dashboard and Contract Q&A

## Contribution

My work focused on the dashboard and chat experience, especially the path from reviewing contracts to asking questions about one.

## Dashboard: from status to next action

The dashboard gives users an at-a-glance view of contract status: uploaded, analyzing, complete, or failed. It keeps the key next steps close to the overview, including uploading a PDF or asking about an analyzed contract. Recent contracts, favorites, and the full list help users return to a document without searching through the whole workflow. My focus was making these parts clear and easy to navigate.

## Chat: questions with contract context

The Q&A flow starts by choosing an analyzed contract. Suggested questions about obligations, termination, and renewal help users get started. Each answer points back to the page, clause, and supporting passage, so the user can check the response against the contract. The conversation view also makes it easier to continue a previous discussion.

## Why this contribution matters

The dashboard helps users see where each contract stands; the chat helps them investigate a specific document. Together, they provide a straightforward route from contract overview to a focused question and a source-backed answer.

## Python example: formatting contract references

This standalone example shows Python dataclasses, type hints, iteration, and filtering while formatting the page and clause references shown beside an answer. It illustrates the project flow and is not presented as production code already integrated into the application.

```python
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class ContractSource:
    page: int
    clause: str
    excerpt: str


def format_sources(sources: Iterable[ContractSource]) -> list[str]:
    references = []
    for source in sources:
        if source.page < 1:
            continue

        excerpt = source.excerpt.strip()
        if not excerpt:
            continue

        label = f"Page {source.page}"
        clause = source.clause.strip()
        if clause:
            label += f" - {clause}"

        references.append(f"{label}: {excerpt}")

    return references


example_sources = [
    ContractSource(3, "Renewal", "The term renews annually."),
    ContractSource(0, "Invalid page", "This source is skipped."),
]
print("\n".join(format_sources(example_sources)))
```

## Short explanation

> I focused on the dashboard and contract chat: making contract status and next steps easier to see, then helping users ask about an analyzed contract and verify answers against their source.
