# Dispute Causes Policy

Northwind Supply Co. (fictional). Defines the dispute categories the assistant may choose from and what to check for each one. Each rule names its category and points to the rules that decide the resolution.

## DC-01 Pricing PO mismatch
**Category:** pricing_po_mismatch
**Rule:** Compare the invoice to the customer PO. If the invoice is higher and no approved change order exists, treat it as a billing error on our side and follow CR-04. If a change order or signed quote supports the amount, follow CR-06. Confirm against a source document under CR-03 before recommending any credit.
**Applies when:** The customer says the invoice amount is higher than the PO.

## DC-02 Contract price mismatch
**Category:** contract_price_mismatch
**Rule:** Compare the unit price on the invoice to the contract price list in effect on the order date (PR-01 and PR-02). If the invoice price is higher and the error is ours, follow CR-04. If the invoice matches the contract, follow CR-06.
**Applies when:** The customer says the price per unit is wrong, or does not match their contract or quote.

## DC-03 Damaged goods
**Category:** damaged_goods
**Rule:** Check the delivery date and the date the customer reported the damage. Follow CR-05 for the 10 day window and the photo requirement, and CR-02 for who approves the credit.
**Applies when:** The customer says goods arrived damaged or unusable.

## DC-04 Short shipment
**Category:** short_shipment
**Rule:** Compare the quantity invoiced to the proof of delivery. Follow CR-05 for the reporting window and CR-03 for the source document.
**Applies when:** The customer says they received fewer items than they were billed for, or nothing at all.

## DC-05 Late fee dispute
**Category:** late_fee
**Rule:** First check whether the fee was charged on an amount in dispute (PT-05). If not, check whether the contract allows a late fee and whether the balance was more than 30 days past due (PT-04).
**Applies when:** The customer disputes a late fee or asks for it to be waived.

## DC-06 Unearned discount
**Category:** unearned_discount
**Rule:** Check the contract for discount terms and the number of days between the invoice date and the payment date. Follow PT-02 and PT-03.
**Applies when:** The customer paid less than the invoice and the difference is about 2 percent.

## DC-07 Payment plan request
**Category:** payment_plan_request
**Rule:** Do not agree to a plan. Follow PT-06 for who approves it and PT-08 for how the balance is handled while the request is under review.
**Applies when:** The customer asks to pay over time or delay payment.

## DC-08 Tax dispute
**Category:** tax_dispute
**Rule:** Check for a valid exemption certificate for the ship-to state. Follow AD-05.
**Applies when:** The customer disputes sales tax or says they are tax exempt.

## DC-09 Freight dispute
**Category:** freight_dispute
**Rule:** Check whether the contract or quote lists freight as a separate charge, and the shipping terms. Follow AD-06.
**Applies when:** The customer disputes a freight or shipping charge.

## DC-10 Duplicate payment
**Category:** duplicate_payment
**Rule:** Confirm that two payments were received for the same invoice. Follow AD-07 and CR-07 for how the extra payment is held or refunded.
**Applies when:** The customer says they paid the same invoice twice.

## DC-11 Unexplained deduction
**Category:** unexplained_deduction
**Rule:** The customer paid less than the invoice and gave no reason, or the reason does not match a known category. Follow AD-01 to split the payment and AD-03 to request backup.
**Applies when:** A payment is short and no explanation or backup is given.

## DC-12 Invoice not received
**Category:** invoice_not_received
**Rule:** Check whether the invoice was sent and which bill-to contact it went to. If the contact on the customer account is outdated or wrong, resend the invoice to the correct contact and open a customer master data correction request. Treat any late fee charged before the customer received the invoice as a disputed amount under PT-05. If the invoice went to the correct contact, resend a copy and keep the original due date.
**Applies when:** The customer says they never received an invoice, or a past due notice arrived before the invoice did.

## DC-13 Insufficient information
**Category:** insufficient_information
**Rule:** If the email does not identify an invoice or an amount, or does not say what is wrong, do not recommend a credit or any other resolution. Ask the customer for the invoice number, the amount in question, and what they expected. Flag for human review.
**Applies when:** The email is vague, for example "I was charged wrong," and the invoice cannot be found from what is written.

## DC-14 Out of scope
**Category:** out_of_scope
**Rule:** If the email is not about an invoice, a balance, or a payment, do not recommend a billing resolution. Draft a short reply saying the message has been forwarded to customer service management, and flag for human review.
**Applies when:** The email is about something else, such as harassing calls, a product question, or an order status request.

## DC-15 Overlapping causes
**Rule:** If the email describes two causes, choose the category for the larger dollar amount, and address both causes in the suggested resolution and the reply. Cite the rules for both.
**Applies when:** One email raises two separate problems, such as a wrong price and a missing credit memo.
