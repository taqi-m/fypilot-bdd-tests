Feature: Supervisor Grading Rubric
  As a signed-in supervisor
  I want to enter rubric scores for a student
  So that the total grade is calculated automatically

  Scenario: Supervisor updates rubric scores
    Given I am signed in as a supervisor on the supervisor page
    When I set rubric scores to 40, 40
    Then the total grade shows "90"
