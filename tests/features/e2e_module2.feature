Feature: Module 2 Archive Search
  As a signed-in user
  I want to search the project archive in Module 2
  So that I can filter past FYP records

  Scenario: User searches the archive in Module 2
    Given I am signed in as a student on Module 2
    When I search the archive for "AI"
    Then the Module 2 total label is visible
