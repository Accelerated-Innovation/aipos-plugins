@feature
Feature: Setup Blueprint — Capture
  As a client product leader
  I want to choose the AIPOS components, signal sources and source owners for my organization
  So that discovery starts from my choices instead of from a blank workshop

  @rule:blueprint-minimum
  Rule: A Blueprint can only be completed with at least one component and at least one signal source

    @mvp @functional @scenario:complete-with-minimum
    Scenario: Leader completes a Blueprint with one component and one source
      Given a product leader has selected the "Opportunity Engine" component
      And has selected "Support tickets" as a signal source with an owner named
      When the leader completes the Blueprint
      Then the Blueprint shows as "Complete"

    @mvp @edge-case @scenario:block-without-source
    Scenario: Leader cannot complete a Blueprint with no signal source
      Given a product leader has selected the "Opportunity Engine" component
      And has selected no signal sources
      When the leader tries to complete the Blueprint
      Then the Blueprint stays "In progress"
      And the leader is told to choose at least one signal source

  @rule:owner-per-source
  Rule: Every selected signal source must have a named owner with a role and work email

    @mvp @functional @scenario:owner-recorded
    Scenario: Owner details are recorded for a selected source
      Given a product leader has selected "CRM updates" as a signal source
      When the leader names "Sales Operations Manager" with a work email as its owner
      Then "CRM updates" shows its owner's role and email

    @mvp @edge-case @scenario:missing-owner-blocks
    Scenario: A source without an owner blocks completion
      Given a product leader has selected "Recorded sales calls" with no owner named
      When the leader tries to complete the Blueprint
      Then the Blueprint stays "In progress"
      And "Recorded sales calls" is marked as needing an owner

  @rule:modules-locked
  Rule: Build and Govern stay locked until the Blueprint is complete

    @v1 @functional @scenario:locked-before-complete
    Scenario: Build is locked while the Blueprint is in progress
      Given an organization's Blueprint is "In progress"
      When a product leader opens the Build module
      Then the leader is told Build unlocks once the Blueprint is complete

  @rule:save-and-resume
  Rule: Progress on a Blueprint is kept until the leader returns

    @v1 @functional @scenario:resume-progress
    Scenario: Leader resumes a partly completed Blueprint
      Given a product leader selected two components and left the Blueprint
      When the leader returns to the Blueprint
      Then the two components are still selected

  @rule:contact-visibility
  Rule: Source-owner contact details are visible only to the client's portal admins and the assigned facilitation team

    @mvp @nfr-privacy @nfr-security @scenario:contacts-hidden-from-others
    Scenario: A non-admin client user cannot see source-owner emails
      Given a Blueprint lists an owner email for "Support tickets"
      When a client user who is not a portal admin views the Blueprint
      Then the owner's email is not shown
