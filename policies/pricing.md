# Pricing Policy

Northwind Supply Co. (fictional). Governs which price applies to an order and how pricing errors are corrected.

## PR-01 Contract price controls
**Rule:** The price on the customer's active contract price list controls over the standard list price. A signed quote controls if the contract is silent on that item.
**Applies when:** The customer disputes a unit price and has a contract or signed quote.

## PR-02 Price effective date
**Rule:** The price in effect on the order date applies to the whole order, even if the order ships or is invoiced after a price change. A price increase applies to new orders only, after 30 days written notice to the customer.
**Applies when:** The invoice price reflects a price change that took effect after the customer placed the order.

## PR-03 Quote validity
**Rule:** A signed quote is honored for the validity period printed on it. If no period is printed, it is honored for 30 days from the quote date.
**Applies when:** The customer cites a quote price that is lower than the invoice price.

## PR-04 Unit of measure errors
**Rule:** The invoice must use the same unit of measure as the PO. A mismatch, such as each versus case, is a billing error on our side. Credit the difference under CR-04.
**Applies when:** The invoice quantity or unit price looks wrong by a fixed multiple.

## PR-05 Volume tier pricing
**Rule:** A volume tier price applies when the contract states the tier threshold and the customer has met it. Earlier orders are repriced only if the contract allows retroactive tiers. If it does not, no credit is issued under CR-06.
**Applies when:** The customer says they qualify for a lower price tier.

## PR-06 Pricing errors from customer master data
**Rule:** If the wrong price came from the pricing record on the customer account, credit the difference under CR-04 and open a customer master data correction request so the same error is not repeated on later invoices.
**Applies when:** The same price error appears on more than one invoice for the same customer.
