Feature: Student Dashboard
  As a signed-in student
  I want to view my dashboard
  So that I can see my welcome banner and FYP stage

  Scenario: Student opens dashboard and sees welcome banner
    Given I am signed in as a student on the dashboard
    Then the student welcome banner is visible
