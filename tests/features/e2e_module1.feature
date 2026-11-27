Feature: Module 1 Funding Requests
  As a signed-in student
  I want to submit a funding request in Module 1
  So that it appears in my requests list

  Scenario: Student submits a funding request in Module 1
    Given I am signed in as a student on Module 1
    When I submit a funding request titled "GPU Cloud Credits" for "5000" with purpose "Model training"
    Then the Module 1 request list contains "GPU Cloud Credits"
