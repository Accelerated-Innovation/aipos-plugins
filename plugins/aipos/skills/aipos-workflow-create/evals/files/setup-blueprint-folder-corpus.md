# Journey notes: a client sets up their AIPOS Blueprint

Source key for this repository: `aipos-dryrun`. No tracker is connected, so no package has a
tracker key.

## What the team described in the walkthrough

A client's product leader picks the AIPOS components they want to use, then picks the signal
sources discovery should draw on and names an owner for each source. The leader can leave and
come back later, and their choices are still there. When they are done, they complete the
Blueprint; it only completes with at least one component, at least one source, and an owner for
every source.

Once it is complete, the Insights Portal hands over to the facilitation team: it sends them a
brief listing the leader's choices, and drafts one connector request per source, addressed to
that source's owner. The facilitation team reviews the drafts and sends them. The leader is told
what happens next and that no source has been connected yet.

## Feature packages in the repository

```text
features/
  AIPOS-BP-capture/
    feature_source.md
    acceptance.feature
    nfrs.md
  AIPOS-BP-handover/
    feature_source.md
    acceptance.feature
    nfrs.md
```

`features/AIPOS-BP-capture/acceptance.feature` declares:

```gherkin
@rule:blueprint-minimum
Rule: A Blueprint can only be completed with at least one component and at least one signal source
  @scenario:complete-with-minimum
  @scenario:block-without-source

@rule:owner-per-source
Rule: Every selected signal source must have a named owner with a role and work email
  @scenario:owner-recorded
  @scenario:missing-owner-blocks

@rule:modules-locked
Rule: Build and Govern stay locked until the Blueprint is complete
  @scenario:locked-before-complete

@rule:save-and-resume
Rule: Progress on a Blueprint is kept until the leader returns
  @scenario:resume-progress

@rule:contact-visibility
Rule: Source-owner contact details are visible only to the client's portal admins and the assigned facilitation team
  @scenario:contacts-hidden-from-others
```

`features/AIPOS-BP-handover/acceptance.feature` declares:

```gherkin
@rule:brief-on-complete
Rule: Completing a Blueprint produces a discovery-session brief for the assigned facilitation team
  @scenario:brief-lists-choices

@rule:request-per-source
Rule: Each selected signal source gets one connector request addressed to its owner
  @scenario:one-request-per-source
  @scenario:requests-are-drafts

@rule:no-configuration-claim
Rule: The leader is told what happens next, and that no source has been connected yet
  @scenario:next-steps-shown
```

No `features.json` has been produced yet.
