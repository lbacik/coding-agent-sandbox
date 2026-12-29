# coding-agent sandbox

Owned by the Agent Identity credential (S0a) and written to by `agent preflight` (S0b). See docs/contract/v1-runtime-contract.md in lbacik/coding-agent.

## Receipt example

```python
from sandbox_pricing.receipt import LineItem, Receipt

receipt = Receipt(discount_percent=10)
receipt.add(LineItem("Apple", 2, 150))
receipt.add(LineItem("Bread", 1, 275))

print(receipt.render())
```

Output:

```text
2 x Apple                           3.00
1 x Bread                           2.75
Subtotal                            5.75
Discount                            0.58
Total                               5.17
```
