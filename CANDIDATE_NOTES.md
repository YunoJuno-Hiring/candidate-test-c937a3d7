# Matt Limb - YunoJuno Technical Task Submission

Before moving forward, a note about AI. This submission was not aided by AI due to the fact I do not own a private AI assistant, local or cloud provided. I do not use them on any private projects, but will and do use them professionally. 

At the end of this document, I shall detail my steps for approaching this problem using AI, to demonstrate the skills I posess when using it.

## Task Choice

For this submission, I have chosen to complete Task B - The Monthy billing run.

I chose this task for two main reasons. Firstly, it shows my consideration in data modelling and secondly a large portion of my career so far has been focused on the backend with Python. I believe this is where my skillset best shines. Additionally, it sounded like a lot of fun, with the added bonus of there being lots to talk about after the implementation.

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

As such, The following Database Fields make sense to me:

Invoice:
    - contract FK to `contracts.Contract`
    - billing_period CharField representing the given month in `YYYY-MM` format.

An Invoice doesn't need static fields, unlike the LineItem. This is due to the fact that incidental things like Company name and emails to send to, might and should change over time.

Notes After Implementation: Looking back on this, storing an invoice wholly in the DB with links to the original data, is probably better, assuming we are generating these every time. In a Production system, I can see invoices being generated once, and stored as a PDF in an Object store ike S3. Regenerating invoices would be rare.

InvoiceLineItem:
    - date representing the date of the given timesheet
    - hours representing the number of hours worked
    - daily_rate representing the number of hours worked. This has no bearing on the daily rate, but is useful information to display on an invoice and as an audit trail.
    - timesheet_entry - A FK to the `contracts.TimesheetEntry` model to enable tracability to an exact timesheet. Is not used in the API, but is useful for auditing to show exactly where data has come from.

InvoiceLineItem replicates some contract fields here by design. This allows the invoice to be accurate to the period it was generated for. If the contract terms change, or is extended, the invoice stays the same for auditing and compliance.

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
- Find all approved timesheets which fall within the month for the company and:
    - Find the contract associated
    - Discover or create an invoice
    - Discover or create the invoice line item

Must consider:
    - Limit this to only the logged in company.
    - Add checks to not create a new invoice every time.
        - Add a check to ensure that existing invoices cannot recieve new line items.


### Invoice List

This endpoint needs to return all invoices for the current month, for the current users' company.

- I can borrow the serialiser and the parsing functionality for billing run. This functionity is used around the project, so makes sense to borrow.
    - Rename the serialiser to be more generic.

Need to provide the following shape:

```json
[
    {"id": "1", "name": "name"}
]
```

I think I will add the `name` in here, and tweak the frontend to use it. This will allow the invoice to show a friendlier name to the admin user, and will aide in them finding the right invoice when looking for one.

I ended up not needing the date parsing functions, as the month string is all I needed. The Serialiser still verified that the date is a valid format.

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
I decided to create this quite flat to enable flexiable layouts in the future, and to make it easy to read for assessment.

I needed to write 2 - one for the invoice and one for the invoice line item. These will rely heavily on custom fields on the model. This allows for the custom renaming, and processing required for some of these fields, which would be complex to achieve in DRF, making things harder to maintain.

- Tweak the URL to take in a UUID. That way we can avoid having to check the UUID. We can leverage a Django built-in UUID checks for that.

### Email

To send the emails, I need to render the Invoice as JSON and send it to both company and freelancer.
- This could be done as 1 email with the freelancer or the company BCCd in. For privacy reasons, I will send this to the company and BCC in the freelancer. 
- Reducing the number of emails being sent will be beneficial cost wise, but also for the ability to retry the email.

- The email will need to be sent in the billing process, a background task would be nice, so that the email process can happen seperately from the HTTP request.
- Have a table to register failed email sends. This way we can track when an invoice has failed, and can re-send the invoice if a Freelancer or company reports not recieving an email.

## Next Steps (If you had another four hours on this, what would you do.)

If I could spend longer on this, I would strive to make the billing system entirely event driven. I would do this because billing can be a longer on-going task. This could easily take longer than a HTTP request window if a company had a significant amount of contractors working for them and submitting timesheets for 5 working days a week. Moving these into Django Tasks, using Celery as a backend would let these tasks take as long as they need, without impacting the user.

Additionally, I would also switch the task backend to something which supports the `.using(run_after=)` syntax to allow for exponential backoff on re-running these checks. This would then help the system cope with temporary high loads on the email service and allow the emails to arrive eventually. For this task, I'm using the ImmediateBackend, which does not support this. This is a weakness of this design, as compared to a fully production solution.


## Workflow

As explained above, I wrote all code in this submission by hand. This is how I approach this:

1. I break the problem down into smaller chunks which can be completed indervidually. In this case, I broke things down into [The Invoice (Data Design)](#the-invoice) which included discovery of expected data shapes, [Billing Run View - Before Email](#billing-run-view---before-email) which included the deisgn and implementation of the biggest endpoint, [Invoice List](#invoice-list) and [Invoice Detail](#invoice-detail).
2. During each task, I detailed the requirements I thought would be necessary for completing that task, noting down data shapes and very rough logic.
3. Implementation of the task. This covered building any components and tests necessary for ensuring things work as intended. Any additional notes are written down and code is committed a bit at a time. Lots of research takes place here, and refreshing my memory of usage of tools like Django and DRF. Constant testing with a local app, tests and re-reading everything to ensure my logic is correct.
4. Reassess requirements at the end of the task.
5. Repeat 2, 3, 4 per task.

If I were to tackle this with AI, I would follow the following steps:

1. Break the problem down into small tasks. This would allow me to familiarise myself with the problem space and the codebase I'm writing in.
2. Write spec documents for each task. These will be descriptive, detailed and provide the following things:
    - Strict acceptance criteria for each part of the task
    - Any references to code, websites or information I think might be useful to the AI Agent.
    - Any design decisions made before getting the Agent involved. Such as, making sure we use a particular technology, or a data layout agreed ahead of time.
3. Ask the AI Agent to read the repository for context, and get it read and plan the task in detail, ask questions and provide references necessary.
4. Manual review of the AI Generated plan. Within the plan itself, I write updates and notes tweaking the design, answering questions, correcting assumptions and making sure its stayed on task.
5. Ask the AI Agent to review the plan, making any changes to the plan as it goes along.
6. Repeat 4 and 5 until I'm satisfied the deisgn is solid and isn't missing anything crutial.
7. Ask the AI to break the task down into subtasks, and review.
8. 1 by 1, I ask the AI to work through the subtasks.
9. I review the code, documentation and tests generated to ensure nothing has been missed. Work with the AI to clean up and change things I want changing.
10. I get the AI to review its work, adhearing to strict success criteria.
11. Repeat 8, 9 and 10 until all subtasks have been complete.
12. One final AI review (by a different model preferably).
