# Mahmoud — Dashboard and Chat

## Contribution

My contribution focused on refining MAEEN's dashboard, contract-list access, and chat flow for contract questions.

## Dashboard and contract list

- Organized the dashboard around four contract states: uploaded, analyzing, complete, and analysis failed.
- Kept the main actions easy to reach: upload a PDF or ask about an analyzed contract.
- Improved the recent-contract area so users can continue reviewing a file, open favorites, or view all contracts.
- Made the dashboard's purpose clear: check progress and move directly to the next contract task.

## Contract chat and Q&A

- Focused the inquiry flow on selecting an analyzed contract before asking a question.
- Included suggested prompts about obligations, termination conditions, and renewal terms to help users begin.
- Emphasized source-backed answers that show the page, clause, and supporting excerpt, so users can verify a response against the original document.
- Kept the conversation centered on the selected contract and made previous conversations easier to return to.

## Value to the user

The dashboard and chat connect a clear flow: check a contract's status, open or select it, ask a focused question, and verify the answer against its source. This makes the main contract tasks easier to reach and keeps Q&A grounded in the document.

## Python example: validating a chat question

This standalone example demonstrates Python type hints, input normalization, and validation before a contract question is processed.

```python
def normalize_question(question: str, max_length: int = 2000) -> str:
    """Normalize and validate one contract question."""
    if not isinstance(question, str):
        raise TypeError("question must be a string")
    if max_length <= 0:
        raise ValueError("max_length must be positive")

    normalized = " ".join(question.split())
    if not normalized:
        raise ValueError("question cannot be empty")
    if len(normalized) > max_length:
        raise ValueError(f"question cannot exceed {max_length} characters")

    return normalized

clean_question = normalize_question("  What are the   renewal terms?  ")
print(clean_question)
```

## Presentation notes

- **Dashboard:** contract status overview, recent contracts, upload action, favorites, and access to the full list.
- **Chat:** select an analyzed contract, ask about key terms, and review the supporting source with the answer.

> I worked on the MAEEN dashboard and contract chat, focusing on contract status, recent files, and a question flow that helps users check answers against the source text.
