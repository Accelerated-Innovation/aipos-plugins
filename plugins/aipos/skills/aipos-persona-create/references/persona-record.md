# The persona record

What goes on the page, in what order, and the JSON the renderer checks.

## Sections every persona has

| Order | Section | Key | What it says |
|---|---|---|---|
| 1 | Role and type | `role`, `type` | A specific role, such as "Support team lead". Never "users" |
| 2 | Summary | `summary` | Two sentences at most: who they are and what they need |
| 3 | In their words | `quote` | Optional. One real, unidentifiable quote with its reference |
| 4 | At a glance | `snapshot` | Two to six facts that matter: industry, company size, team, seniority, experience |
| 5 | What they're trying to do | `job` | The job, stated as they would state it |
| 6 | Goals | `goals` | The outcomes they want, and why |
| 7 | Frustrations | `frustrations` | What gets in the way today |
| 8 | How they do it today | `today` | Tools, workarounds and habits |
| 9 | What success looks like | `success` | How they would know it worked |
| 10 | Where they look for information | `information` | People, sites, events and communities they trust |
| 11 | How to reach them | `channels` | How they prefer to be contacted |

## Sections added by type

| Type | `type` | Extra sections |
|---|---|---|
| User | `user` | Key situation (`scenario`): one concrete moment when they would use the product |
| Buyer | `buyer` | How they decide (`criteria`), Likely objections (`objections`), Who else decides (`influencers`) |
| Customer | `customer` | What they value (`values`), What worries them (`worries`) |
| Internal user | `internal` | Rules they work within (`constraints`), What would help them adopt it (`adoption`) |

One person can use and buy. Choose the type that matches the decision the persona is for, and
mention the other in the summary.

## How they work (optional)

Up to five scales from 1 to 5 in `traits`, such as "New to software" to "Expert", or "Works alone"
to "Works with others". Each needs a mark like any other statement. Leave the scales out when they
would all be assumptions: a slider looks like a measurement.

## Marks

| Mark | Meaning | Needs a reference |
|---|---|---|
| `E` | A cited source shows it | Yes |
| `I` | Inferred from cited evidence | Yes, what it was inferred from |
| `A` | Assumption, or rests only on the description | No |

## The JSON

```json
{
  "contract": "persona-set.v1",
  "product": "Support response assistant",
  "source": {"mode": "supplied", "synthetic": false,
             "captured_at": "2026-12-24T10:00:00+00:00", "note": "Six interview notes"},
  "personas": [
    {
      "id": "support-team-lead",
      "type": "user",
      "primary": true,
      "role": "Support team lead",
      "status": "draft",
      "summary": {"text": "Runs a shift of agents and answers for reply times.", "basis": "E", "refs": ["interview-02"]},
      "quote": {"text": "I triage by scrolling.", "ref": "interview-02"},
      "snapshot": [{"label": "Team", "text": "8 to 12 agents", "basis": "E", "refs": ["interview-02"]}],
      "sections": {
        "job": [{"text": "Get the most urgent tickets answered first", "basis": "E", "refs": ["interview-02"]}]
      },
      "traits": [{"low": "New to software", "high": "Expert", "value": 4, "basis": "I", "refs": ["interview-04"]}],
      "open_questions": [{"text": "How many tickets does a shift handle?", "owner": "Product Manager"}]
    }
  ]
}
```

- `source.mode` is `connected` (graph reads in this session), `supplied` (records given to the
  session) or `described` (the user's description only). In `described` mode every mark is `A`.
- `status` is `draft` or `confirmed`. Confirmed needs `confirmed_by` with a `role` and a `date`.
- `illustrative_name` is optional. The page labels it as illustrative.
- An empty or missing section shows as "Not known yet".
