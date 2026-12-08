@feature
Feature: Setup Blueprint — Handover
  As a client product leader
  I want my completed Blueprint turned into a brief and source requests
  So that the discovery session starts from my choices and source owners know what is needed

  @rule:brief-on-complete
  Rule: Completing a Blueprint produces a discovery-session brief for the assigned facilitation team

    @mvp @functional @scenario:brief-lists-choices
    Scenario: The brief lists the chosen components, sources and owners
      Given a Blueprint with the "Opportunity Engine" component and "Support tickets" owned by a "Support Manager"
      When the leader completes the Blueprint
      Then the facilitation team receives a brief listing "Opportunity Engine", "Support tickets" and the "Support Manager" as owner

  @rule:request-per-source
  Rule: Each selected signal source gets one connector request addressed to its owner

    @mvp @functional @scenario:one-request-per-source
    Scenario: Two sources produce two requests
      Given a completed Blueprint with "Support tickets" and "CRM updates", each with an owner
      When the handover runs
      Then two connector requests are drafted, one addressed to each owner

    @mvp @functional @scenario:requests-are-drafts
    Scenario: Connector requests are not sent automatically
      Given a connector request has been drafted for "Support tickets"
      When the facilitation team opens the request
      Then the request shows as "Draft — not sent"

  @rule:no-configuration-claim
  Rule: The leader is told what happens next, and that no source has been connected yet

    @mvp @functional @scenario:next-steps-shown
    Scenario: Leader sees next steps after completing
      Given a product leader has just completed the Blueprint
      When the completion screen is shown
      Then the leader is told the facilitation team will arrange the discovery session
      And the leader is told that no signal source has been connected yet
