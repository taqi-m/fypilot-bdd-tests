Feature: End-to-End Login Flow
  As a FYPilot user
  I want to sign in through the web login page
  So that I am redirected to my dashboard

  Scenario: Student signs in via the browser login page
    Given I open the FYPilot login page
    When I sign in as a student with email "l226543@lhr.nu.edu.pk" and password "password123"
    Then the browser navigates to "dashboard.html"

  Scenario: Supervisor changes role from dropdown and signs in
    Given I open the FYPilot login page
    When I fill in email "sup.1@lhr.nu.edu.pk" and password "password123"
    And I select role "supervisor" from the role dropdown
    And I submit the login form
    Then the browser navigates to "supervisor.html"

  Scenario: Invalid email keeps login submit button disabled
    Given I open the FYPilot login page
    When I fill in email "sup.1@nu.edu.pk" and password "password123"
    Then the login submit button remains disabled
