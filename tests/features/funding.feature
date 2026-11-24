Feature: Funding Ledger Management
  As a FYPilot student or supervisor
  I want to submit, approve, and reject funding requests
  So that project expenses are tracked accurately

  Scenario: Submitting a funding request adds a pending item
    Given an empty funding ledger
    When a funding request is submitted for "Cloud GPU Credits" with amount 5000
    Then the ledger has 1 item
    And the total pending amount is 5000

  Scenario: Approving a funding request reduces total pending amount
    Given an empty funding ledger
    And a submitted funding request for "Hardware Sensor Kit" with amount 3500
    When the funding request is approved
    Then the request status is "Approved"
    And the total pending amount is 0

  Scenario: Rejecting a funding request reduces total pending amount
    Given an empty funding ledger
    And a submitted funding request for "Conference Travel" with amount 12000
    When the funding request is rejected
    Then the request status is "Rejected"
    And the total pending amount is 0
