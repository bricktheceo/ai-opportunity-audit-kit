# AI Automation ROI Calculator Worksheet

Use this to turn an automation idea into a simple business case a local service owner can understand in under five minutes.

## Inputs

| Field | Value |
| --- | --- |
| Monthly inbound leads/calls |  |
| Estimated missed or delayed responses (%) |  |
| Average job value |  |
| Close rate on qualified leads (%) |  |
| Hours/week spent on this workflow |  |
| Loaded hourly cost |  |
| Estimated automation cost/month |  |

## Revenue recovery estimate

```text
missed_leads = monthly_leads × missed_response_rate
recoverable_jobs = missed_leads × close_rate
recovered_revenue = recoverable_jobs × average_job_value
```

## Time savings estimate

```text
monthly_hours_saved = weekly_hours_saved × 4.33
time_value = monthly_hours_saved × hourly_cost
```

## Simple monthly ROI

```text
gross_value = recovered_revenue + time_value
net_value = gross_value - automation_cost
roi_multiple = gross_value / automation_cost
```

## Client-facing phrasing

> Based on conservative inputs, this workflow appears to be worth about **$____/month gross** and **$____/month net after tool cost**. If we can launch it without disrupting existing operations, it is a strong candidate for a first automation pilot.

## Red flags

- No measurable lead, time, or retention metric.
- Requires access to sensitive customer data before trust is established.
- Owner cannot commit to checking the workflow weekly during the first month.
- Automation cost is higher than conservative gross value.
