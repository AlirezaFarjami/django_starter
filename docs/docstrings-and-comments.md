# 📝 Docstring & Comment Guidelines

We aim for clear, self-explanatory code. Docstrings and comments are used only when they add meaningful context.

## Principles

Priority: write clean, readable code first then add a docstring. Use comments only for cases that still need clarification.

Readable code over explanations – prefer good names and structure over adding comments.

Break it down. If a long function needs many explanations, split it into smaller, well-named functions instead.

Focus on purpose and reasoning:

- **What** → what this code does (the feature or task).
- **Why** → why it exists (the business rule or design decision).
- **How** → don't restate the implementation; the code itself shows this.

## Module Docstrings

Add only if the module's role in the project isn't obvious.

Useful for clarifying boundaries between apps or where to find specific logic.

```python
"""
Billing models.

Contains subscription plans, invoices, and transactions.
Payment gateway logic is handled in the `payments` app.
"""
```

## Class Docstrings

Document the domain meaning, constraints, or unusual behavior.

Always include docstrings when inheriting from an existing class (explain why you're inheriting) or overwriting a method (explain why the default behavior was changed).

```python
class CustomUser(AbstractUser):
    """
    Custom user model.

    Inherits from Django's AbstractUser to add 'is_subscriber'
    and 'subscription_plan' fields for billing logic.
    """
```

## Function & Method Docstrings

Add for public or non-trivial functions.

Start with a one-line summary, then add purpose, inputs/outputs, and important rules.

### ❌ Bad (describes how):

```python
def apply_tax(amount):
    """
    Multiplies amount by 1.2 and returns it.
    """
```

### ✅ Good (explains what and why):

```python
def apply_tax(amount: Decimal) -> Decimal:
    """
    Apply 20% VAT to the given amount.

    Required by EU billing regulations.
    """
```

## Inline Comments

Use sparingly, above the code.

Focus on reasoning, business constraints, or framework quirks — not code mechanics.

### ✅ Good:

```python
# Retries are capped at 3 to avoid hammering the external API.
retries += 1
```

---

 **Rule of Thumb**: Write clean code first. Use docstrings to explain what the code is for and why it exists. Add comments only when the intent can't be made clear by naming or structure.