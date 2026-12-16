# Matt Limb - YunoJuno Technical Task Submission

Before moving forward, a note about AI. This submission was not aided by AI due to the fact I do not own a private AI assistant, local or cloud provided. I do not use them on any private projects, but will and do use them professionally. 

At the end of this document, I shall detail my steps for approaching this problem using AI, to demonstrate the skills I posess when using it.

## Task Choice

For this submission, I have chosen to complete Task B - The Monthy billing run.

I chose this task for two main reasons. Firstly, it shows my consideration in data modelling and secondly a large portion of my career so far has been focused on the backend with Python development. I believe this is where I can do the best job.

## Implementation Notes

### Frontend Expectations
- GET /billing
    This queries `/api/invoices/?month=${month}`. This expects a JSON document back with the following shape.
    ```json
    [
        {
            "id": 1
        }
    ]
    ```
    Other details are ignored. The frontend stringifies the ID so can cope with a number if required. A UUID might be a good option for this instead of an integer, but, since this is also used as the name - a more descriptive ID might be more useful.
- POST /billing
    This queries `/api/billing/runs/`. This expects back a JSON object in the following shape.
    ```json
    {
        'run_id': 'stub',
        'invoices_generated': 0,
        'status': 'completed',
    }
    ```
- GET /billing/invoices/:id
    This queries `/api/invoices/${id}/`. This excpects a JSON object in any shape. The page just shows the raw JSON. This gives flexiability in how I can layout this data.

### The Invoice

An Invoice is the billing period for a Freelancer Contract for a given period. Each Invoice needs to be unique on these fields.

This invoice should try to capture the state of the billing period satically, whilst allowing for small changes, like company and freelancer email address changes.

As such, The following Database Fields make sense:

Invoice:
    - contract FK to `contracts.Contract`
    - billing_period CharField representing the given month in `YYYY-MM` format.

InvoiceLineItem:
    - date representing the date of the given timesheet
    - hours representing the number of hours worked
    - daily_rate representing the number of hours worked. This has no bearing on the daily rate, but is useful information to display on an invoice.
    - timesheet_entry - A FK to the `contracts.TimesheetEntry` model to enable tracability to an exact timesheet. Is not used in the API, but is useful information for any billing questions.

There should be no status here, for the simple reason that the Invoice expects only Approved timesheets.

JSON Shape:
```json
{
    "id": 1,
    "company_id": 1,
    "company_name": "",
    "freelancer_name": "",
    "freelancer_id": 1,
    "invoice_period": "2026-12",
    "line_items": [
        {
            "date": "2026-12-05",
            "hours_worked": "8",
            "day_rate": 500.00,
        }
    ],
    "balance_due": 500.00
}
```

### Billing Run View - Before Email

This endpoint needs to complete the following tasks:

- Parse the request body from the JSON and reject malformed months.
    ```json
    {
        "month": "2026-12"
    }
    ```
- Find all timesheets which fall within the month and:
    - Find the contract associated
    - Discover or create an invoice
    - Discover or create the invoice line item

Must consider:
    - Limit this to only the logged in company.
    - Add checks to not create a new invoice every time.
        - Add a check to ensure that existing invoices cannot recieve new line items.

### Invoice List

This endpoint needs to return all invoices for the current month, for the current users' company.

- I can borrow the serialiser and the parsing functionality for billing run. This functionity is known to work, so why not.
    - Rename the serialiser to be more generic.

Need to provide the following shape:

```json
[
    {"id": "1", "name": "name"}
]
```

I think I will add the name in here, and tweak the front-end for a better user experience.

I ended up not needing the date parsing functions.

### Invoice Detail

- Write a serializer to take an Invoice and emit the JSON in the following shape:
```json
{
    "id": 1,
    "company_id": 1,
    "company_name": "",
    "freelancer_name": "",
    "freelancer_id": 1,
    "invoice_period": "2026-12",
    "line_items": [
        {
            "date": "2026-12-05",
            "hours_worked": "8",
            "day_rate": 500.00,
        }
    ],
    "balance_due": 500.00
}
```
I needed to write 2 - one for the invoice and one for the invoice line item.

- Tweak the URL to take in a UUID. That way we can avoid having to check the UUID. We can leverage a Django built-in feature for that.

### Email

To send the emails, I need to render the Invoice as JSON and send it to both company and freelancer.
- This could be done as 1 email with the freelancer or the company BCCd in. For privacy reasons, I will send this to the company and BCC in the freelancer. 
- Reducing the number of emails being sent will be beneficial cost wise, but also for the ability to retry the email.

- The email will need to be sent in the billing process - but a background task would be easier.

- Have a table to register failed email sends.

## Next Steps

## How I would tackle this with AI


## Task 

Task B — Backend: Monthly billing run
A way for finance to generate monthly invoices from approved hours.

The frontend is fully wired. The "Billing" page has a month/year picker and a "Run billing" button that POSTs to /api/billing/runs/. Below it, a list of generated invoices reads from GET /api/invoices/?month=YYYY-MM. Clicking an invoice opens a detail view from GET /api/invoices/<id>/. All three endpoints currently exist as stubs that return hardcoded payloads. The UI is wired to these endpoints, but the backend does not yet implement the behaviour.

What you need to build:

Implementation of those endpoints which results in us delivering invoices for approved entries in the selected period.
Any supporting data models you think are appropriate.
When an invoice is created, an email goes to the company's billing_email (seeded) and to the freelancer. Mailpit catches everything, check localhost:8025 to see what arrived.
A note on the medium. In production, an invoice would be a PDF or an e-invoice document with a legally compliant schema. For this exercise, an email containing the invoice content is a stand-in for that delivery.

What we're looking for: data modelling, idempotency thinking, transaction boundaries (what happens if the email send fails after the invoice row is committed?), and what you choose to test.