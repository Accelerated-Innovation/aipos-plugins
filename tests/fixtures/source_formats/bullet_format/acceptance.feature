Feature: Setup Blueprint handover

  Rule: A completed Blueprint produces a discovery-session brief

    Scenario: The leader completes the Blueprint
      Given a leader has filled in every required Blueprint section
      When the leader completes the Blueprint
      Then a discovery-session brief is produced for the facilitation team
